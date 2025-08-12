# Memory management improvements
import weakref
import gc
from contextlib import contextmanager
from typing import Optional
import threading
import queue

class MemoryEfficientBuffer:
    """Memory-efficient message buffer with automatic cleanup"""
    
    def __init__(self, max_size: int = 8192):
        self.max_size = max_size
        self.buffer = ""
        self._overflow_count = 0
    
    def append(self, data: str) -> None:
        self.buffer += data
        
        # Prevent memory bloat
        if len(self.buffer) > self.max_size:
            self._cleanup_buffer()
    
    def extract_messages(self, delimiter: str = "UPDATE_") -> List[str]:
        """Extract complete messages and clean buffer"""
        messages = []
        
        while delimiter in self.buffer:
            start_idx = self.buffer.find(delimiter)
            next_idx = self.buffer.find(delimiter, start_idx + len(delimiter))
            
            if next_idx == -1:
                # Incomplete message, keep in buffer
                break
            
            message = self.buffer[start_idx:next_idx]
            messages.append(message)
            self.buffer = self.buffer[next_idx:]
        
        return messages
    
    def _cleanup_buffer(self):
        """Emergency buffer cleanup"""
        self._overflow_count += 1
        # Keep only last 1KB
        self.buffer = self.buffer[-1024:]
        
        if self._overflow_count > 10:
            # Force garbage collection
            gc.collect()
            self._overflow_count = 0

class ResourceManager:
    """Centralized resource management"""
    
    def __init__(self):
        self._resources = weakref.WeakSet()
        self._cleanup_callbacks = []
    
    def register_resource(self, resource):
        """Register resource for automatic cleanup"""
        self._resources.add(resource)
    
    def register_cleanup(self, callback):
        """Register cleanup callback"""
        self._cleanup_callbacks.append(callback)
    
    def cleanup_all(self):
        """Cleanup all registered resources"""
        for callback in self._cleanup_callbacks:
            try:
                callback()
            except Exception as e:
                print(f"Cleanup error: {e}")
        
        # Force garbage collection
        gc.collect()

@contextmanager
def managed_socket_connection(host: str, port: int, timeout: int = 5):
    """Context manager for socket connections"""
    sock = None
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        sock.connect((host, port))
        yield sock
    except Exception as e:
        raise e
    finally:
        if sock:
            try:
                sock.close()
            except:
                pass

class OptimizedMessageListener:
    """Memory-efficient message listener"""
    
    def __init__(self, server_ip: str, port: int):
        self.server_ip = server_ip
        self.port = port
        self.buffer = MemoryEfficientBuffer()
        self.message_queue = queue.Queue(maxsize=100)
        self.running = False
        self._thread: Optional[threading.Thread] = None
    
    def start(self):
        """Start listening in background thread"""
        if self.running:
            return
        
        self.running = True
        self._thread = threading.Thread(target=self._listen_loop, daemon=True)
        self._thread.start()
    
    def stop(self):
        """Stop listening and cleanup"""
        self.running = False
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=2)
    
    def get_message(self, timeout: float = 1.0) -> Optional[str]:
        """Get next message from queue"""
        try:
            return self.message_queue.get(timeout=timeout)
        except queue.Empty:
            return None
    
    def _listen_loop(self):
        """Main listening loop with proper resource management"""
        reconnect_count = 0
        max_reconnects = 10
        
        while self.running and reconnect_count < max_reconnects:
            try:
                with managed_socket_connection(self.server_ip, self.port) as sock:
                    sock.send(f"LISTEN:{CLIENT_NAME}".encode())
                    reconnect_count = 0  # Reset on successful connection
                    
                    while self.running:
                        try:
                            data = sock.recv(4096)
                            if not data:
                                break
                            
                            self.buffer.append(data.decode('utf-8', errors='ignore'))
                            messages = self.buffer.extract_messages()
                            
                            for message in messages:
                                if not self.message_queue.full():
                                    self.message_queue.put(message)
                                else:
                                    # Drop oldest message to prevent memory bloat
                                    try:
                                        self.message_queue.get_nowait()
                                        self.message_queue.put(message)
                                    except queue.Empty:
                                        pass
                        
                        except socket.timeout:
                            continue
                        except Exception as e:
                            print(f"Message receive error: {e}")
                            break
            
            except Exception as e:
                print(f"Connection error: {e}")
                reconnect_count += 1
                if self.running:
                    time.sleep(min(reconnect_count * 2, 30))  # Exponential backoff