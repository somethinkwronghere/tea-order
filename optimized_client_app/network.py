# Advanced Network Management
import socket
import threading
import queue
import time
import json
from typing import Optional, Callable, Dict, Any, List
from concurrent.futures import ThreadPoolExecutor, Future
from dataclasses import dataclass
from enum import Enum
from contextlib import contextmanager

from .error_handling import handle_errors, NetworkError, ErrorSeverity
from .config import config

class ConnectionState(Enum):
    DISCONNECTED = "DISCONNECTED"
    CONNECTING = "CONNECTING"
    CONNECTED = "CONNECTED"
    RECONNECTING = "RECONNECTING"
    ERROR = "ERROR"

@dataclass
class NetworkMessage:
    type: str
    data: Any
    timestamp: float
    retry_count: int = 0
    max_retries: int = 3

class ConnectionPool:
    def __init__(self, host: str, port: int, pool_size: int = 5):
        self.host = host
        self.port = port
        self.pool_size = pool_size
        self.available_connections = queue.Queue(maxsize=pool_size)
        self.active_connections = set()
        self.lock = threading.Lock()
        self._initialize_pool()
    
    def _initialize_pool(self):
        for _ in range(min(2, self.pool_size)):  # Start with 2 connections
            try:
                conn = self._create_connection()
                self.available_connections.put(conn)
            except Exception:
                pass  # Will create on demand
    
    def _create_connection(self) -> socket.socket:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(config.network.client_timeout)
        try:
            sock.connect((self.host, self.port))
            return sock
        except Exception as e:
            sock.close()
            raise e
    
    @contextmanager
    def get_connection(self, timeout: float = 5.0):
        conn = None
        try:
            try:
                conn = self.available_connections.get(timeout=timeout)
            except queue.Empty:
                conn = self._create_connection()
            
            with self.lock:
                self.active_connections.add(conn)
            
            yield conn
            
        except Exception as e:
            if conn:
                try:
                    conn.close()
                except:
                    pass
            raise e
        finally:
            if conn:
                with self.lock:
                    if conn in self.active_connections:
                        self.active_connections.remove(conn)
                
                # Return to pool if still valid
                try:
                    # Simple test - don't send empty data
                    conn.settimeout(1)
                    if not self.available_connections.full():
                        self.available_connections.put(conn)
                    else:
                        conn.close()
                except:
                    try:
                        conn.close()
                    except:
                        pass
    
    def close_all(self):
        with self.lock:
            for conn in self.active_connections:
                try:
                    conn.close()
                except:
                    pass
            self.active_connections.clear()
        
        while not self.available_connections.empty():
            try:
                conn = self.available_connections.get_nowait()
                conn.close()
            except:
                pass

class NetworkService:
    def __init__(self, host: str = None, port: int = None):
        self.host = host or config.network.server_ip
        self.port = port or config.network.server_port
        self.connection_pool = ConnectionPool(self.host, self.port, config.network.connection_pool_size)
        self.executor = ThreadPoolExecutor(max_workers=10)
        self.message_queue = queue.Queue()
        self.response_callbacks: Dict[str, Callable] = {}
        self.state = ConnectionState.DISCONNECTED
        self.reconnect_attempts = 0
        self.max_reconnect_attempts = config.network.max_retries
        
        self._start_workers()
    
    def _start_workers(self):
        self.message_worker = threading.Thread(target=self._message_worker, daemon=True)
        self.message_worker.start()
    
    def _message_worker(self):
        while True:
            try:
                message = self.message_queue.get(timeout=1)
                if message is None:  # Shutdown signal
                    break
                
                self._process_message(message)
                self.message_queue.task_done()
            
            except queue.Empty:
                continue
            except Exception as e:
                print(f"Message worker error: {e}")
    
    @handle_errors("Network message processing", show_user=False)
    def _process_message(self, message: NetworkMessage):
        try:
            with self.connection_pool.get_connection(timeout=5) as conn:
                # Send message
                data = json.dumps({
                    'type': message.type,
                    'data': message.data,
                    'timestamp': message.timestamp
                }).encode('utf-8')
                
                conn.send(len(data).to_bytes(4, 'big'))
                conn.send(data)
                
                # Read response
                response_length = int.from_bytes(conn.recv(4), 'big')
                response_data = conn.recv(response_length)
                response = json.loads(response_data.decode('utf-8'))
                
                # Handle response
                if message.type in self.response_callbacks:
                    self.response_callbacks[message.type](response)
                
                self.state = ConnectionState.CONNECTED
                self.reconnect_attempts = 0
                
        except Exception as e:
            self.state = ConnectionState.ERROR
            
            if message.retry_count < message.max_retries:
                message.retry_count += 1
                time.sleep(2 ** message.retry_count)  # Exponential backoff
                self.message_queue.put(message)
            else:
                raise NetworkError(
                    f"Failed to send message after {message.max_retries} retries: {e}",
                    severity=ErrorSeverity.HIGH,
                    user_message="Sunucu ile iletişim kurulamadı. Lütfen bağlantınızı kontrol edin."
                )
    
    def send_message_async(self, message: NetworkMessage) -> Future:
        future = self.executor.submit(self._queue_message, message)
        return future
    
    def _queue_message(self, message: NetworkMessage):
        self.message_queue.put(message)
        return True
    
    @handle_errors("Order sending")
    def send_order(self, client_name: str, order: str, note: str, total_price: str) -> bool:
        try:
            with self.connection_pool.get_connection() as conn:
                message = f"{client_name}:{order}:{note}:{total_price}".encode('utf-8')
                conn.send(message)
                return True
        except Exception as e:
            raise NetworkError(
                f"Failed to send order: {e}",
                severity=ErrorSeverity.HIGH,
                user_message="Sipariş gönderilemedi. Lütfen tekrar deneyin."
            )
    
    @handle_errors("Computer list retrieval", show_user=False)
    def get_computer_list(self) -> Optional[List[str]]:
        try:
            with self.connection_pool.get_connection() as conn:
                conn.send("GET_COMPUTER_LIST".encode('utf-8'))
                response = conn.recv(4096).decode('utf-8')
                print(f"Computer list response: {response}")
                computers = json.loads(response)
                print(f"Parsed computers: {computers}")
                return computers
        except Exception as e:
            print(f"Failed to get computer list: {e}")
            return None
    
    @handle_errors("Stock check", show_user=False)
    def check_stock(self, items: List[str]) -> str:
        try:
            with self.connection_pool.get_connection() as conn:
                conn.send(f"CHECK_STOCK:{','.join(items)}".encode())
                response = conn.recv(4096).decode()
                return response
        except Exception as e:
            return "ERROR"
    
    @handle_errors("Server note retrieval", show_user=False)
    def get_server_note(self) -> str:
        try:
            with self.connection_pool.get_connection() as conn:
                conn.send("GET_SERVER_NOTE".encode())
                response = conn.recv(4096).decode()
                return response
        except Exception as e:
            return "Sunucu notu alınamadı."
    
    @handle_errors("Menu data retrieval", show_user=False)
    def get_menu_data(self) -> Optional[Dict[str, Any]]:
        try:
            with self.connection_pool.get_connection() as conn:
                conn.send("GET_MENU".encode('utf-8'))
                response = conn.recv(4096).decode('utf-8')
                print(f"Menu data response: {response}")
                menu_data = json.loads(response)
                print(f"Parsed menu data: {menu_data}")
                return menu_data
        except Exception as e:
            print(f"Failed to get menu data: {e}")
            return None
    
    @handle_errors("Prices data retrieval", show_user=False)
    def get_prices_data(self) -> Optional[Dict[str, float]]:
        try:
            with self.connection_pool.get_connection() as conn:
                conn.send("GET_PRICES".encode('utf-8'))
                response = conn.recv(4096).decode('utf-8')
                print(f"Prices data response: {response}")
                prices_data = json.loads(response)
                print(f"Parsed prices data: {prices_data}")
                return prices_data
        except Exception as e:
            print(f"Failed to get prices data: {e}")
            return None
    
    @handle_errors("Stock data retrieval", show_user=False)
    def get_stock_data(self) -> Optional[Dict[str, bool]]:
        try:
            with self.connection_pool.get_connection() as conn:
                conn.send("GET_STOCK".encode('utf-8'))
                response = conn.recv(4096).decode('utf-8')
                print(f"Stock data response: {response}")
                stock_data = json.loads(response)
                print(f"Parsed stock data: {stock_data}")
                return stock_data
        except Exception as e:
            print(f"Failed to get stock data: {e}")
            return None
    
    def register_response_callback(self, message_type: str, callback: Callable):
        self.response_callbacks[message_type] = callback
    
    def get_connection_state(self) -> ConnectionState:
        return self.state
    
    def shutdown(self):
        self.message_queue.put(None)  # Shutdown signal
        self.executor.shutdown(wait=True)
        self.connection_pool.close_all()

class MessageListener:
    def __init__(self, host: str, port: int, client_name: str):
        self.host = host
        self.port = port
        self.client_name = client_name
        self.running = False
        self.listener_thread: Optional[threading.Thread] = None
        self.message_handlers: Dict[str, Callable] = {}
        self.reconnect_delay = 1
        self.max_reconnect_delay = 60
        self.connection_state = ConnectionState.DISCONNECTED
        self.message_queue = queue.Queue(maxsize=100)
    
    def register_handler(self, message_type: str, handler: Callable):
        self.message_handlers[message_type] = handler
    
    def start(self):
        if self.running:
            return
        
        self.running = True
        self.listener_thread = threading.Thread(target=self._listen_loop, daemon=True)
        self.listener_thread.start()
    
    def stop(self):
        self.running = False
        if self.listener_thread and self.listener_thread.is_alive():
            self.listener_thread.join(timeout=5)
    
    def get_message(self, timeout: float = 1.0) -> Optional[str]:
        try:
            return self.message_queue.get(timeout=timeout)
        except queue.Empty:
            return None
    
    def _listen_loop(self):
        while self.running:
            try:
                self._connect_and_listen()
            except Exception as e:
                print(f"Connection error: {e}")
                self.connection_state = ConnectionState.ERROR
                
                if self.running:
                    time.sleep(self.reconnect_delay)
                    self.reconnect_delay = min(self.reconnect_delay * 2, self.max_reconnect_delay)
    
    def _connect_and_listen(self):
        self.connection_state = ConnectionState.CONNECTING
        
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(config.network.client_timeout)
            sock.connect((self.host, self.port))
            
            listen_msg = f"LISTEN:{self.client_name}".encode('utf-8')
            sock.send(listen_msg)
            
            self.connection_state = ConnectionState.CONNECTED
            self.reconnect_delay = 1
            
            buffer = b""
            while self.running:
                try:
                    data = sock.recv(4096)
                    if not data:
                        break
                    
                    buffer += data
                    
                    # Process complete messages
                    while b'\n' in buffer:
                        line, buffer = buffer.split(b'\n', 1)
                        if line:
                            message = line.decode('utf-8', errors='ignore')
                            if not self.message_queue.full():
                                self.message_queue.put(message)
                            else:
                                # Drop oldest message
                                try:
                                    self.message_queue.get_nowait()
                                    self.message_queue.put(message)
                                except queue.Empty:
                                    pass
                
                except socket.timeout:
                    continue
                except Exception as e:
                    print(f"Receive error: {e}")
                    break
    
    def process_messages(self):
        """Process queued messages (call from main thread)"""
        processed = 0
        while processed < 10:  # Limit processing per call
            message = self.get_message(timeout=0.001)
            if not message:
                break
            
            self._handle_message(message)
            processed += 1
    
    def _handle_message(self, message: str):
        try:
            print(f"Processing message: {message}")
            if message.startswith("UPDATE_"):
                parts = message.split(":", 1)
                if len(parts) == 2:
                    msg_type = parts[0]
                    msg_data = parts[1]
                    
                    print(f"Message type: {msg_type}, Data: {msg_data}")
                    if msg_type in self.message_handlers:
                        print(f"Calling handler for {msg_type}")
                        self.message_handlers[msg_type](msg_data)
                    else:
                        print(f"No handler found for {msg_type}")
                        print(f"Available handlers: {list(self.message_handlers.keys())}")
            elif message in ["DELIVERED", "CANCELED"]:
                # Handle status messages
                print(f"Status message received: {message}")
        
        except Exception as e:
            print(f"Message handling error: {e}")
            import traceback
            traceback.print_exc()

# Global network service instance
network_service = NetworkService()
message_listener = None

def initialize_network(client_name: str):
    """Initialize network services"""
    global message_listener
    message_listener = MessageListener(
        config.network.server_ip,
        config.network.server_port,
        client_name
    )
    return message_listener