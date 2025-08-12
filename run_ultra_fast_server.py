#!/usr/bin/env python3
# Ultra Fast Server Launcher with Performance Optimizations

import sys
import os
import time
import gc
import threading

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def optimize_server_performance():
    """Apply server-level performance optimizations"""
    # Disable garbage collection during startup
    gc.disable()
    
    # Set thread stack size for better memory usage
    threading.stack_size(65536)  # 64KB stack size
    
    print("🚀 Server performance optimizations applied")

def main():
    """Ultra fast server launcher"""
    print("🍵 Tea Order System - Ultra Fast Server v2.1")
    print("=" * 50)
    
    start_time = time.time()
    
    try:
        # Apply performance optimizations
        optimize_server_performance()
        
        # Import performance boost first
        from performance_boost import apply_performance_patches, network_optimizer
        apply_performance_patches()
        
        # Re-enable garbage collection after startup
        gc.enable()
        
        # Import and run optimized server
        from optimized_server_app.main import main as server_main
        
        startup_time = time.time() - start_time
        print(f"⚡ Server started in {startup_time:.2f} seconds")
        
        # Run the server
        server_main()
        
    except KeyboardInterrupt:
        print("\n👋 Server interrupted by user")
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Make sure all required modules are installed:")
        print("pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Server startup error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        print("🔄 Server cleanup...")
        gc.collect()
        print("✅ Server cleanup complete")

if __name__ == "__main__":
    main()