#!/usr/bin/env python3
# Ultra Fast Client Launcher with Performance Optimizations

import sys
import os
import time
import gc

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def optimize_python_performance():
    """Apply Python-level performance optimizations"""
    # Disable garbage collection during startup for faster loading
    gc.disable()
    
    # Set recursion limit for better performance
    sys.setrecursionlimit(1500)
    
    print("🚀 Python performance optimizations applied")

def main():
    """Ultra fast client launcher"""
    print("🍵 Tea Order System - Ultra Fast Client v2.1")
    print("=" * 50)
    
    start_time = time.time()
    
    try:
        # Apply performance optimizations
        optimize_python_performance()
        
        # Import performance boost first
        from performance_boost import apply_performance_patches
        apply_performance_patches()
        
        # Re-enable garbage collection after startup
        gc.enable()
        
        # Import and run optimized client
        from optimized_client_app.main import main as client_main
        
        startup_time = time.time() - start_time
        print(f"⚡ Client started in {startup_time:.2f} seconds")
        
        # Run the application
        client_main()
        
    except KeyboardInterrupt:
        print("\n👋 Application interrupted by user")
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Make sure all required modules are installed:")
        print("pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Startup error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        print("🔄 Cleaning up...")
        gc.collect()
        print("✅ Cleanup complete")

if __name__ == "__main__":
    main()