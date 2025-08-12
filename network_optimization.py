# Advanced network and threading optimizations
import asyncio
import socket
import threading
import queue
import time
import json
from typing import Optional, Callable, Dict, Any
from concurrent.futures import ThreadPoolExecutor, Future
from dataclasses import dataclass
from enum import Enum
import ssl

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
    """Connection pool for efficient socket management"""
    
    def __init__(self, host: str, port: int, pool_size: int = 5):
        self.host = host
        self.port = port
        self.pool_size = pool_size
        self.available_connections = queue.Queue(maxsize=pool_size)
        self.active_connections = set()
        self.lock = threading.Lock()
        self._initialize_pool()
    
    def _initialize_pool(self):
        """Initialize connection pool"""
        for _ in range(self.pool_size):
            try:
                conn = self._create_connection()
                self.available_connections.put(conn)
            except Exception as e:
                print(f"Failed to create initial connection: {e}")
    
    def _create_connection(self) -> socket.socket:
        """Create a new socket connection"""
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(10)
        sock.connect((self.host, self.port))
        return sock
    
    def get_connection(self, timeout: float = 5.0) -> Optional[socket.socket]:
        """Get connection from pool"""
        try:
            conn = self.available_connections.get(timeout=timeout)
            with self.lock:
                self.active_connections.add(conn)
            return conn
        except queue.Empty:
            # Try to create new connection if pool is empty
            try:
                conn = self._create_connection()
                with self.lock:
                    self.active_connections.add(conn)
                return conn
            except Exception:
                return None
    
    def return_connection(self, conn: socket.socket):
        """Return connection to pool"""
        with self.lock:
            if conn in self.active_connections:
                self.active_connections.remove(conn)
        
        # Check if connection is still valid
        try:
            conn.send(b'')  # Test connection
            if not self.available_connections.full():
                self.available_connections.put(conn)
            else:
                conn.close()
        except:
            conn.close()
    
    def close_all(self):
        """Close all connections"""
        with self.lock:
            # Close active connections
            for conn in self.active_connections:
                try:
                    conn.close()
                except:
                    pass
            self.active_connections.clear()
        
        # Close available connections
        while not self.available_connections.empty():
            try:
                conn = self.available_connections.get_nowait()
                conn.close()
            except:
                pass

class AsyncNetworkService:
    """Asynchronous network service with connection pooling"""
    
    def __init__(self, host: str, port: int, pool_size: int = 5):
        self.host = host
        self.port = port
        self.connection_pool = ConnectionPool(host, port, pool_size)
        self.executor = ThreadPoolExecutor(max_workers=10)
        self.message_queue = queue.Queue()
        self.response_callbacks: Dict[str, Callable] = {}
        self.state = ConnectionState.DISCONNECTED
        self.reconnect_attempts = 0
        self.max_reconnect_attempts = 10
        
        # Start background workers
        self._start_workers()
    
    def _start_workers(self):
        """Start background worker threads"""
        self.message_worker = threading.Thread(target=self._message_worker, daemon=True)
        self.message_worker.start()
        
        self.heartbeat_worker = threading.Thread(target=self._heartbeat_worker, daemon=True)
        self.heartbeat_worker.start()
    
    def _message_worker(self):
        """Background worker for processing messages"""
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
    
    def _heartbeat_worker(self):
        """Background worker for connection health checks"""
        while True:
            try:
                time.sleep(30)  # Heartbeat every 30 seconds
                self._send_heartbeat()
            except Exception as e:
                print(f"Heartbeat error: {e}")
    
    def _process_message(self, message: NetworkMessage):
        """Process a single message"""
        try:
            conn = self.connection_pool.get_connection(timeout=5)
            if not conn:
                if message.retry_count < message.max_retries:
                    message.retry_count += 1
                    self.message_queue.put(message)
                return
            
            try:
                # Send message
                data = json.dumps({
                    'type': message.type,
                    'data': message.data,
                    'timestamp': message.timestamp
                }).encode('utf-8')
                
                conn.send(len(data).to_bytes(4, 'big'))  # Send length first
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
                
            finally:
                self.connection_pool.return_connection(conn)
        
        except Exception as e:
            print(f"Message processing error: {e}")
            self.state = ConnectionState.ERROR
            
            # Retry if possible
            if message.retry_count < message.max_retries:
                message.retry_count += 1
                time.sleep(2 ** message.retry_count)  # Exponential backoff
                self.message_queue.put(message)
    
    def _send_heartbeat(self):
        """Send heartbeat to maintain connection"""
        heartbeat = NetworkMessage(
            type="HEARTBEAT",
            data={"client_id": "client_001"},
            timestamp=time.time()
        )
        self.send_message_async(heartbeat)
    
    def send_message_async(self, message: NetworkMessage) -> Future:
        """Send message asynchronously"""
        future = self.executor.submit(self._queue_message, message)
        return future
    
    def _queue_message(self, message: NetworkMessage):
        """Queue message for processing"""
        self.message_queue.put(message)
        return True
    
    def send_order(self, order_data: Dict[str, Any]) -> Future:
        """Send order asynchronously"""
        message = NetworkMessage(
            type="ORDER",
            data=order_data,
            timestamp=time.time()
        )
        return self.send_message_async(message)
    
    def register_response_callback(self, message_type: str, callback: Callable):
        """Register callback for message responses"""
        self.response_callbacks[message_type] = callback
    
    def get_connection_state(self) -> ConnectionState:
        """Get current connection state"""
        return self.state
    
    def shutdown(self):
        """Shutdown network service"""
        # Stop workers
        self.message_queue.put(None)  # Shutdown signal
        
        # Shutdown executor
        self.executor.shutdown(wait=True)
        
        # Close connections
        self.connection_pool.close_all()

class ReliableMessageListener:
    """Reliable message listener with automatic reconnection"""
    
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
    
    def register_handler(self, message_type: str, handler: Callable):
        """Register message handler"""
        self.message_handlers[message_type] = handler
    
    def start(self):
        """Start message listener"""
        if self.running:
            return
        
        self.running = True
        self.listener_thread = threading.Thread(target=self._listen_loop, daemon=True)
        self.listener_thread.start()
    
    def stop(self):
        """Stop message listener"""
        self.running = False
        if self.listener_thread and self.listener_thread.is_alive():
            self.listener_thread.join(timeout=5)
    
    def _listen_loop(self):
        """Main listening loop with reconnection logic"""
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
        """Connect to server and listen for messages"""
        self.connection_state = ConnectionState.CONNECTING
        
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(10)
            sock.connect((self.host, self.port))
            
            # Send listen request
            listen_msg = f"LISTEN:{self.client_name}".encode('utf-8')
            sock.send(listen_msg)
            
            self.connection_state = ConnectionState.CONNECTED
            self.reconnect_delay = 1  # Reset delay on successful connection
            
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
                            self._handle_message(line.decode('utf-8', errors='ignore'))
                
                except socket.timeout:
                    continue
                except Exception as e:
                    print(f"Receive error: {e}")
                    break
    
    def _handle_message(self, message: str):
        """Handle received message"""
        try:
            # Parse message type
            if message.startswith("UPDATE_"):
                parts = message.split(":", 1)
                if len(parts) == 2:
                    msg_type = parts[0]
                    msg_data = parts[1]
                    
                    if msg_type in self.message_handlers:
                        self.message_handlers[msg_type](msg_data)
                    else:
                        print(f"No handler for message type: {msg_type}")
        
        except Exception as e:
            print(f"Message handling error: {e}")

# Usage example:
class ModernNetworkClient:
    """Modern network client with all optimizations"""
    
    def __init__(self, host: str, port: int, client_name: str):
        self.network_service = AsyncNetworkService(host, port)
        self.message_listener = ReliableMessageListener(host, port, client_name)
        
        # Setup message handlers
        self.message_listener.register_handler("UPDATE_PRICES", self._handle_price_update)
        self.message_listener.register_handler("UPDATE_STOCK", self._handle_stock_update)
        self.message_listener.register_handler("UPDATE_MENU", self._handle_menu_update)
        
        # Setup response callbacks
        self.network_service.register_response_callback("ORDER", self._handle_order_response)
    
    def start(self):
        """Start network client"""
        self.message_listener.start()
    
    def stop(self):
        """Stop network client"""
        self.message_listener.stop()
        self.network_service.shutdown()
    
    def send_order_async(self, order_data: Dict[str, Any]) -> Future:
        """Send order asynchronously"""
        return self.network_service.send_order(order_data)
    
    def _handle_price_update(self, data: str):
        """Handle price update message"""
        try:
            prices = json.loads(data)
            print(f"Prices updated: {prices}")
            # Update local price cache
        except Exception as e:
            print(f"Price update error: {e}")
    
    def _handle_stock_update(self, data: str):
        """Handle stock update message"""
        try:
            stock = json.loads(data)
            print(f"Stock updated: {stock}")
            # Update local stock cache
        except Exception as e:
            print(f"Stock update error: {e}")
    
    def _handle_menu_update(self, data: str):
        """Handle menu update message"""
        try:
            menu = json.loads(data)
            print(f"Menu updated: {menu}")
            # Update local menu cache
        except Exception as e:
            print(f"Menu update error: {e}")
    
    def _handle_order_response(self, response: Dict[str, Any]):
        """Handle order response"""
        if response.get('status') == 'success':
            print("Order sent successfully!")
        else:
            print(f"Order failed: {response.get('error', 'Unknown error')}")
    
    def get_connection_status(self) -> Dict[str, str]:
        """Get connection status"""
        return {
            'network_service': self.network_service.get_connection_state().value,
            'message_listener': self.message_listener.connection_state.value
        }