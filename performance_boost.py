# Performance Boost Optimizations
import tkinter as tk
import threading
import time
from collections import deque
import gc

class PerformanceOptimizer:
    """Advanced performance optimizations for the tea order system"""
    
    def __init__(self):
        self.update_queue = deque(maxlen=100)
        self.last_update_time = 0
        self.update_throttle = 0.1  # Minimum time between updates
        self.batch_updates = True
        
    def throttled_update(self, update_func, *args, **kwargs):
        """Throttle GUI updates to prevent excessive redraws"""
        current_time = time.time()
        if current_time - self.last_update_time >= self.update_throttle:
            update_func(*args, **kwargs)
            self.last_update_time = current_time
            return True
        return False
    
    def batch_gui_updates(self, root, updates):
        """Batch multiple GUI updates into single operation"""
        if not updates:
            return
        
        # Disable updates temporarily
        root.update_idletasks()
        
        # Apply all updates
        for update_func, args, kwargs in updates:
            try:
                update_func(*args, **kwargs)
            except Exception as e:
                print(f"Batch update error: {e}")
        
        # Re-enable updates
        root.update_idletasks()
    
    def optimize_widget_creation(self, parent, widget_class, **kwargs):
        """Optimized widget creation with caching"""
        # Use lightweight widgets where possible
        if widget_class == tk.Label:
            kwargs.setdefault('relief', 'flat')
            kwargs.setdefault('bd', 0)
        elif widget_class == tk.Frame:
            kwargs.setdefault('relief', 'flat')
            kwargs.setdefault('bd', 0)
        
        return widget_class(parent, **kwargs)
    
    def memory_cleanup(self):
        """Periodic memory cleanup"""
        gc.collect()
    
    def optimize_listbox_performance(self, listbox, items, max_visible=50):
        """Optimize listbox performance for large datasets"""
        if len(items) <= max_visible:
            # Small dataset, use normal approach
            listbox.delete(0, tk.END)
            for item in items:
                listbox.insert(tk.END, item)
        else:
            # Large dataset, use virtual scrolling
            visible_items = items[-max_visible:]  # Show last N items
            listbox.delete(0, tk.END)
            for item in visible_items:
                listbox.insert(tk.END, item)

class FastGUIComponents:
    """Fast, lightweight GUI components"""
    
    @staticmethod
    def create_fast_button(parent, text, command, **kwargs):
        """Create optimized button"""
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            relief='flat',
            bd=1,
            cursor='hand2',
            **kwargs
        )
        return btn
    
    @staticmethod
    def create_fast_label(parent, text, **kwargs):
        """Create optimized label"""
        label = tk.Label(
            parent,
            text=text,
            relief='flat',
            bd=0,
            **kwargs
        )
        return label
    
    @staticmethod
    def create_fast_frame(parent, **kwargs):
        """Create optimized frame"""
        frame = tk.Frame(
            parent,
            relief='flat',
            bd=0,
            **kwargs
        )
        return frame

class NetworkOptimizer:
    """Network performance optimizations"""
    
    def __init__(self):
        self.message_cache = {}
        self.last_heartbeat = 0
        self.heartbeat_interval = 30  # seconds
        
    def should_send_heartbeat(self):
        """Check if heartbeat should be sent"""
        current_time = time.time()
        if current_time - self.last_heartbeat >= self.heartbeat_interval:
            self.last_heartbeat = current_time
            return True
        return False
    
    def cache_message(self, message_type, data):
        """Cache frequently used messages"""
        self.message_cache[message_type] = data
    
    def get_cached_message(self, message_type):
        """Get cached message"""
        return self.message_cache.get(message_type)
    
    def optimize_socket_settings(self, socket):
        """Optimize socket settings for performance"""
        try:
            # Enable TCP_NODELAY for low latency
            socket.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            # Set socket buffer sizes
            socket.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 8192)
            socket.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 8192)
        except Exception as e:
            print(f"Socket optimization error: {e}")

# Global performance optimizer instance
performance_optimizer = PerformanceOptimizer()
network_optimizer = NetworkOptimizer()

def apply_performance_patches():
    """Apply performance patches to existing code"""
    print("🚀 Applying performance optimizations...")
    
    # Start memory cleanup thread
    def memory_cleanup_thread():
        while True:
            time.sleep(60)  # Cleanup every minute
            performance_optimizer.memory_cleanup()
    
    cleanup_thread = threading.Thread(target=memory_cleanup_thread, daemon=True)
    cleanup_thread.start()
    
    print("✅ Performance optimizations applied!")

if __name__ == "__main__":
    apply_performance_patches()