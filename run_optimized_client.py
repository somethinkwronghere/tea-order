#!/usr/bin/env python3
"""
Optimized Tea Order System - Client Application Launcher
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
        import yaml
    except ImportError:
        missing_deps.append("pyyaml")
    
    if missing_deps:
        print("Missing dependencies:")
        for dep in missing_deps:
            print(f"  - {dep}")
        print("\nPlease install missing dependencies:")
        print("pip install pyyaml")
        return False
    
    return True

def create_default_config():
    """Create default configuration files"""
    config_dir = os.path.join(project_root, "config")
    os.makedirs(config_dir, exist_ok=True)
    
    # Create default config.yaml
    config_file = os.path.join(config_dir, "config.yaml")
    if not os.path.exists(config_file):
        default_config = """# Tea Order System Configuration
version: '2.0.0'
debug: false

network:
  server_ip: '192.168.1.107'
  server_port: 12345
  client_timeout: 10
  max_retries: 3
  reconnect_delay: 5
  connection_pool_size: 5
  heartbeat_interval: 30

security:
  password_hash_algorithm: 'pbkdf2_hmac'
  password_iterations: 100000
  session_timeout: 3600
  max_login_attempts: 5
  rate_limit_window: 300
  encryption_enabled: true

ui:
  theme: 'modern'
  window_width: 1200
  window_height: 800
  fullscreen: false
  refresh_rate_ms: 1000
  animation_enabled: true
  font_family: 'Segoe UI'
  font_size: 10

files:
  data_directory: 'C:\\CaySiparis'
  prices_file: 'prices.json'
  user_config_file: 'user_config.json'
  order_log_file: 'siparisler_client.jsonl'
  frequent_orders_file: 'frequent_orders.json'

custom:
  feature_flags:
    new_ui: true
    advanced_logging: false
"""
        
        try:
            with open(config_file, 'w', encoding='utf-8') as f:
                f.write(default_config)
            print(f"Created default configuration: {config_file}")
        except Exception as e:
            print(f"Failed to create config file: {e}")

def main():
    """Main entry point"""
    print("=" * 60)
    print("🍵 Tea Order System v2.0 - Optimized Client")
    print("=" * 60)
    
    # Check dependencies
    if not check_dependencies():
        input("Press Enter to exit...")
        sys.exit(1)
    
    # Create default configuration
    create_default_config()
    
    try:
        # Import and run the application
        from optimized_client_app.main import main as app_main
        app_main()
        
    except ImportError as e:
        print(f"Import error: {e}")
        print("Make sure all required modules are available.")
        traceback.print_exc()
        input("Press Enter to exit...")
        sys.exit(1)
    
    except KeyboardInterrupt:
        print("\n\nApplication interrupted by user.")
        sys.exit(0)
    
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        traceback.print_exc()
        input("Press Enter to exit...")
        sys.exit(1)

if __name__ == "__main__":
    main()