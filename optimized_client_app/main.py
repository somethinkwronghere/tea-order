# Optimized Main Application
import tkinter as tk
from tkinter import messagebox
import sys
import os
import threading
import time

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from .controllers import OrderController
from .gui import create_main_window
from .config import config, config_manager
from .error_handling import handle_errors, error_handler

class TeaOrderApplication:
    def __init__(self):
        self.controller = OrderController()
        self.root: tk.Tk = None
        self.running = True
        
        # Setup error handling
        self._setup_error_handling()
        
        # Create GUI
        self._create_gui()
        
        # Setup menu callbacks
        self._setup_menu()
        
        # Initialize network if user is already selected
        if self.controller.user_manager.is_authenticated():
            # Initialize network and load server data
            self.root.after(100, self._initialize_with_server_data)
        else:
            # Show user selection on first run
            self.root.after(100, lambda: self.controller.show_user_selection(self.root, first_time=True))
        
        # Start background tasks
        self._start_background_tasks()
    
    def _setup_error_handling(self):
        """Setup global error handling"""
        def handle_exception(exc_type, exc_value, exc_traceback):
            if issubclass(exc_type, KeyboardInterrupt):
                sys.__excepthook__(exc_type, exc_value, exc_traceback)
                return
            
            error_handler.handle_error(exc_value, "Global exception handler")
        
        sys.excepthook = handle_exception
    
    def _create_gui(self):
        """Create main GUI"""
        self.root = create_main_window(
            self.controller.get_order_model(),
            self.controller.get_product_catalog()
        )
        
        # Set window title with user name if available
        user_name = self.controller.user_manager.get_current_user()
        if user_name:
            self.root.title(f"Çay Ocağı Sipariş Sistemi - {user_name}")
        
        # Setup window close handler
        self.root.protocol("WM_DELETE_WINDOW", self._on_closing)
        
        # Set menu update callback
        self.controller.set_menu_update_callback(self._on_menu_update)
        self.controller.menu_update_callback = self._on_menu_update
        
        # Set stock update callback
        self.controller.stock_update_callback = self._on_stock_update
    
    def _setup_menu(self):
        """Setup application menu"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # History menu
        history_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="📋 Geçmiş", menu=history_menu)
        history_menu.add_command(label="📊 Son 4 Siparişi Göster", 
                                command=lambda: self.controller.show_last_orders(4))
        
        # Settings menu
        settings_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="⚙️ Ayarlar", menu=settings_menu)
        settings_menu.add_command(label="🌐 IP Değiştir", 
                                 command=self.controller.change_server_ip)
        settings_menu.add_command(label="👤 Kullanıcı Değiştir", 
                                 command=lambda: self.controller.show_user_selection(self.root))
        
        # Note menu
        note_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="📝 Not", menu=note_menu)
        note_menu.add_command(label="📄 Sunucu Notunu Görüntüle", 
                             command=self.controller.view_server_note)
        
        # Frequent orders menu
        frequent_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="⭐ Sık Siparişler", menu=frequent_menu)
        frequent_menu.add_command(label="📋 Sık Siparişleri Göster", 
                                 command=self.controller.show_frequent_orders)
        frequent_menu.add_command(label="➕ Sık Sipariş Ekle", 
                                 command=self.controller.add_frequent_order)
        
        # Order menu
        order_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="🚀 Sipariş", menu=order_menu)
        order_menu.add_command(label="📤 Sipariş Gönder", 
                              command=self.controller.send_order)
        
        # Add order button to GUI
        if hasattr(self.root, 'order_view'):
            order_content = self.root.order_view.parent.winfo_children()[-1]  # Last card
            if hasattr(order_content, 'winfo_children'):
                for child in order_content.winfo_children():
                    if isinstance(child, tk.Frame):
                        from .gui import ModernWidget
                        modern_widget = ModernWidget()
                        send_btn = modern_widget.create_button(
                            child,
                            "🚀 Sipariş Gönder",
                            self.controller.send_order,
                            'success',
                            width=20
                        )
                        send_btn.pack(pady=8, fill='x')
                        break
    
    def _start_background_tasks(self):
        """Start background tasks"""
        # Optimized message processing task
        def process_messages():
            while self.running:
                try:
                    if self.controller.message_listener:
                        # Process server messages in main thread
                        self.root.after_idle(self.controller.process_server_messages)
                    time.sleep(0.5)  # Increased delay to reduce CPU usage
                except Exception as e:
                    print(f"Background task error: {e}")
        
        # Start background thread
        self.bg_thread = threading.Thread(target=process_messages, daemon=True)
        self.bg_thread.start()
        
        # Optimized periodic GUI updates
        self._schedule_periodic_updates()
    
    def _initialize_with_server_data(self):
        """Initialize network and load server data"""
        try:
            self.controller.initialize_network()
            
            # Force a menu update after a short delay to ensure GUI is ready
            self.root.after(1000, self._force_menu_refresh)
        except Exception as e:
            print(f"Failed to initialize network: {e}")
    
    def _force_menu_refresh(self):
        """Force a menu refresh from current catalog data"""
        try:
            menu_data = {
                'other_drinks': self.controller.product_catalog.get_other_drinks(),
                'oralet_flavors': self.controller.product_catalog.get_oralet_flavors()
            }
            self._on_menu_update(menu_data)
        except Exception as e:
            print(f"Error in force menu refresh: {e}")
    
    def _schedule_periodic_updates(self):
        """Schedule optimized periodic GUI updates"""
        if self.running:
            # Process any pending server messages less frequently
            self.controller.process_server_messages()
            
            # Schedule next update with longer interval for better performance
            self.root.after(max(config.ui.refresh_rate_ms * 2, 1000), self._schedule_periodic_updates)
    
    def _on_menu_update(self, menu_data):
        """Handle menu updates from server"""
        if hasattr(self.root, 'product_view'):
            self.root.product_view.update_menu(menu_data)
    
    def _on_stock_update(self, stock_data):
        """Handle stock updates from server"""
        if hasattr(self.root, 'product_view'):
            self.root.product_view.update_stock_status()
    
    @handle_errors("Application shutdown")
    def _on_closing(self):
        """Handle application closing"""
        self.running = False
        
        # Cleanup controller
        self.controller.shutdown()
        
        # Save configuration
        config_manager.save_config()
        
        # Destroy window
        self.root.destroy()
    
    def run(self):
        """Run the application"""
        try:
            print("Starting Tea Order System v2.0 (Optimized)")
            print(f"Configuration loaded from: {config_manager.config_dir}")
            print(f"Server IP: {config.network.server_ip}:{config.network.server_port}")
            print(f"Data directory: {config.files.data_directory}")
            
            # Start main loop
            self.root.mainloop()
            
        except KeyboardInterrupt:
            print("\nApplication interrupted by user")
        except Exception as e:
            error_handler.handle_error(e, "Main application loop")
            messagebox.showerror("Kritik Hata", f"Uygulama çalışırken kritik bir hata oluştu: {e}")
        finally:
            self.running = False
            print("Application shutdown complete")

def main():
    """Main entry point"""
    try:
        # Create and run application
        app = TeaOrderApplication()
        app.run()
        
    except Exception as e:
        print(f"Failed to start application: {e}")
        try:
            messagebox.showerror("Başlatma Hatası", f"Uygulama başlatılamadı: {e}")
        except:
            pass
        sys.exit(1)

if __name__ == "__main__":
    main()