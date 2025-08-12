#!/usr/bin/env python3
"""
Optimized Tea Order System - Server Application Launcher
"""

import sys
import os
import traceback

# Add the project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

def check_dependencies():
    """Check if required dependencies are available"""
    missing_deps = []
    
    try:
        import tkinter
    except ImportError:
        missing_deps.append("tkinter")
    
    try:
        import pygame
    except ImportError:
        missing_deps.append("pygame")
    
    if missing_deps:
        print("Missing dependencies:")
        for dep in missing_deps:
            print(f"  - {dep}")
        print("\nPlease install missing dependencies:")
        print("pip install pygame")
        return False
    
    return True

def create_server_data_directory():
    """Create server data directory"""
    server_data_dir = os.path.join(project_root, "server_data")
    os.makedirs(server_data_dir, exist_ok=True)
    print(f"Server data directory: {server_data_dir}")

def main():
    """Main entry point for optimized server"""
    print("=" * 60)
    print("🍵 Tea Order System v2.0 - Optimized Server")
    print("=" * 60)
    
    # Check dependencies
    if not check_dependencies():
        input("Press Enter to exit...")
        sys.exit(1)
    
    # Create data directory
    create_server_data_directory()
    
    try:
        # Import and run the server application
        from optimized_server_app.main import main as server_main
        server_main()
        
    except ImportError as e:
        print(f"Import error: {e}")
        print("Make sure all required modules are available.")
        traceback.print_exc()
        input("Press Enter to exit...")
        sys.exit(1)
    
    except KeyboardInterrupt:
        print("\n\nServer interrupted by user.")
        sys.exit(0)
    
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        traceback.print_exc()
        input("Press Enter to exit...")
        sys.exit(1)

if __name__ == "__main__":
    main()