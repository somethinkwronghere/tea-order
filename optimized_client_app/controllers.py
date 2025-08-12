# Controllers - Business Logic Coordination
from typing import Optional, Dict, Any, List
import json
import os
from datetime import datetime
import tkinter as tk
from tkinter import messagebox, simpledialog

from .models import OrderModel, ProductCatalog, FrequentOrdersManager
from .network import NetworkService, MessageListener, initialize_network
from .security import SecurityManager, DataValidator
from .error_handling import handle_errors, NetworkError, DataValidationError, ErrorSeverity
from .config import config

class UserManager:
    def __init__(self):
        self.current_user: Optional[str] = None
        self.security_manager = SecurityManager()
        self.user_config_file = os.path.join(config.files.data_directory, config.files.user_config_file)
        self._ensure_data_directory()
    
    def _ensure_data_directory(self):
        os.makedirs(config.files.data_directory, exist_ok=True)
    
    @handle_errors("Loading user configuration")
    def load_user_config(self) -> bool:
        try:
            with open(self.user_config_file, 'r', encoding='utf-8') as f:
                config_data = json.load(f)
                self.current_user = config_data.get('user_name')
                return bool(self.current_user)
        except FileNotFoundError:
            return False
        except Exception as e:
            print(f"Failed to load user config: {e}")
            return False
    
    @handle_errors("Saving user configuration")
    def save_user_config(self, user_name: str) -> bool:
        try:
            config_data = {'user_name': user_name}
            with open(self.user_config_file, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, ensure_ascii=False, indent=2)
            self.current_user = user_name
            return True
        except Exception as e:
            print(f"Failed to save user config: {e}")
            return False
    
    def get_current_user(self) -> Optional[str]:
        return self.current_user
    
    def is_authenticated(self) -> bool:
        return self.current_user is not None

class OrderController:
    def __init__(self):
        self.order_model = OrderModel()
        self.product_catalog = ProductCatalog()
        self.frequent_orders_manager = FrequentOrdersManager()
        self.user_manager = UserManager()
        self.network_service = NetworkService()
        self.message_listener: Optional[MessageListener] = None
        self.data_validator = DataValidator()
        
        # Setup validation rules
        self._setup_validation_rules()
        
        # Load data
        self._load_data()
    
    def _setup_validation_rules(self):
        from .security import ValidationRule
        
        # Order validation rules
        self.data_validator.add_validation_rule('order', ValidationRule(
            'client_name', required=True, min_length=2, max_length=100,
            custom_validator=self.data_validator.custom_validators['client_name'],
            error_message="Geçerli bir müşteri adı girin"
        ))
        
        self.data_validator.add_validation_rule('order', ValidationRule(
            'note', required=False, max_length=120,
            custom_validator=self.data_validator.custom_validators['order_note'],
            error_message="Not 120 karakteri geçemez ve en fazla 3 satır olabilir"
        ))
    
    def _load_data(self):
        # Load user configuration
        self.user_manager.load_user_config()
        
        # Load frequent orders
        frequent_orders_file = os.path.join(config.files.data_directory, config.files.frequent_orders_file)
        self.frequent_orders_manager.load_from_file(frequent_orders_file)
        
        # Set client name in order model
        if self.user_manager.current_user:
            self.order_model.set_client_name(self.user_manager.current_user)
    
    def initialize_network(self):
        """Initialize network services"""
        if self.user_manager.current_user:
            self.message_listener = initialize_network(self.user_manager.current_user)
            
            # Register message handlers
            self.message_listener.register_handler("UPDATE_PRICES", self._handle_price_update)
            self.message_listener.register_handler("UPDATE_STOCK", self._handle_stock_update)
            self.message_listener.register_handler("UPDATE_MENU", self._handle_menu_update)
            self.message_listener.register_handler("UPDATE_NOTE", self._handle_note_update)
            
            print(f"Registered handlers: {list(self.message_listener.message_handlers.keys())}")
            
            # Start listening
            self.message_listener.start()
            print("Message listener started")
            
            # Try to load fresh data from server in background
            self._load_server_data_async()
    
    def get_order_model(self) -> OrderModel:
        return self.order_model
    
    def get_product_catalog(self) -> ProductCatalog:
        return self.product_catalog
    
    def get_frequent_orders_manager(self) -> FrequentOrdersManager:
        return self.frequent_orders_manager
    
    @handle_errors("Adding item to order")
    def add_item(self, name: str, price: float, quantity: int = 1):
        # Check stock
        if not self.product_catalog.is_in_stock(name):
            raise DataValidationError(
                f"Item out of stock: {name}",
                severity=ErrorSeverity.MEDIUM,
                user_message=f"{name} stokta yok!"
            )
        
        self.order_model.add_item(name, price, quantity)
    
    @handle_errors("Sending order")
    def send_order(self) -> bool:
        if not self.user_manager.is_authenticated():
            messagebox.showerror("Hata", "Lütfen önce kullanıcı seçin!")
            return False
        
        if self.order_model.is_empty():
            messagebox.showerror("Hata", "Sepetiniz boş. Lütfen sipariş vermeden önce ürün ekleyin.")
            return False
        
        # Validate order
        order_data = {
            'client_name': self.order_model.get_client_name(),
            'note': self.order_model.get_note(),
            'items': [{'name': item.name, 'quantity': item.quantity} for item in self.order_model.get_items()]
        }
        
        validation_errors = self.data_validator.validate_entity('order', order_data)
        if validation_errors:
            error_messages = []
            for field, errors in validation_errors.items():
                error_messages.extend(errors)
            messagebox.showerror("Doğrulama Hatası", "\n".join(error_messages))
            return False
        
        # Check stock for all items
        items_to_check = [item.name for item in self.order_model.get_items()]
        stock_response = self.network_service.check_stock(items_to_check)
        
        if stock_response == "ERROR":
            messagebox.showerror("Hata", "Stok durumu kontrol edilemedi.")
            return False
        elif stock_response.startswith("OUT_OF_STOCK"):
            out_of_stock_items = stock_response.split(":")[1].split(",")
            messagebox.showerror("Stok Hatası", 
                               f"Aşağıdaki ürünler stokta yok: {', '.join(out_of_stock_items)}")
            return False
        
        # Send order
        try:
            success = self.network_service.send_order(
                self.order_model.get_client_name(),
                self.order_model.to_order_string(),
                self.order_model.get_note(),
                f"{self.order_model.get_total_price():.2f} ₺"
            )
            
            if success:
                # Log order
                self._log_order()
                
                # Clear order
                self.order_model.clear_items()
                self.order_model.set_note("")
                
                # Force GUI refresh
                print("Order cleared, forcing GUI refresh")
                
                messagebox.showinfo("Başarılı", "Siparişiniz başarıyla gönderildi!")
                return True
            else:
                messagebox.showerror("Hata", "Sipariş gönderilemedi!")
                return False
        
        except NetworkError as e:
            messagebox.showerror("Ağ Hatası", e.user_message)
            return False
    
    def _log_order(self):
        """Log order to file"""
        try:
            order_log_file = os.path.join(config.files.data_directory, config.files.order_log_file)
            
            log_entry = {
                "type": "ORDER_CREATED",
                "order_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "client_name": self.order_model.get_client_name(),
                "order": self.order_model.to_order_string(),
                "note": self.order_model.get_note(),
                "total_price": f"{self.order_model.get_total_price():.2f} ₺",
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            
            with open(order_log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")
        
        except Exception as e:
            print(f"Failed to log order: {e}")
    
    @handle_errors("Processing server messages")
    def process_server_messages(self):
        """Process queued server messages (call from main thread)"""
        if self.message_listener:
            self.message_listener.process_messages()
    
    def _handle_price_update(self, data: str):
        try:
            prices = json.loads(data)
            self.product_catalog.update_prices(prices)
            print("Prices updated from server")
        except Exception as e:
            print(f"Failed to update prices: {e}")
    
    def _handle_stock_update(self, data: str):
        try:
            stock = json.loads(data)
            self.product_catalog.update_stock(stock)
            print("Stock updated from server")
            
            # Notify GUI to update stock status (if callback is set)
            if hasattr(self, 'stock_update_callback') and self.stock_update_callback:
                print("Calling stock update callback")
                self.stock_update_callback(stock)
        except Exception as e:
            print(f"Failed to update stock: {e}")
    
    def _handle_menu_update(self, data: str):
        try:
            menu = json.loads(data)
            self.product_catalog.update_menu(menu)
            
            # Notify GUI to update (if callback is set)
            if hasattr(self, 'menu_update_callback') and self.menu_update_callback:
                self.menu_update_callback(menu)
        except Exception as e:
            print(f"Failed to update menu: {e}")
            import traceback
            traceback.print_exc()
    
    def _handle_note_update(self, data: str):
        messagebox.showinfo("Sunucu Notu", f"Sunucu notu güncellendi:\n{data}")
    
    def set_menu_update_callback(self, callback):
        """Set callback for menu updates"""
        self.menu_update_callback = callback
    
    @handle_errors("Showing user selection")
    def show_user_selection(self, parent_window: tk.Tk, first_time: bool = False):
        if not first_time:
            # Verify admin password for changing user
            password = simpledialog.askstring("Şifre", "Yönetici şifresini girin:", show='*')
            if password != "bbtbbt123":  # This should be from config
                messagebox.showerror("Hata", "Yanlış yönetici şifresi!")
                return
        
        # Get computer list from server
        computers = self.network_service.get_computer_list()
        if not computers:
            messagebox.showerror("Hata", "Bilgisayar listesi alınamadı!")
            return
        
        # Create selection window
        selection_window = tk.Toplevel(parent_window)
        selection_window.title("Kullanıcı Seçimi")
        selection_window.geometry("400x500")
        selection_window.transient(parent_window)
        selection_window.grab_set()
        
        # Center window
        screen_width = selection_window.winfo_screenwidth()
        screen_height = selection_window.winfo_screenheight()
        x = (screen_width - 400) // 2
        y = (screen_height - 500) // 2
        selection_window.geometry(f"400x500+{x}+{y}")
        
        tk.Label(selection_window, text="Lütfen kullanıcınızı seçin:", 
                font=("Arial", 14, "bold")).pack(pady=20)
        
        # Listbox with scrollbar
        frame = tk.Frame(selection_window)
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        scrollbar = tk.Scrollbar(frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        listbox = tk.Listbox(frame, yscrollcommand=scrollbar.set, font=("Arial", 12))
        listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=listbox.yview)
        
        for computer in sorted(computers):
            listbox.insert(tk.END, computer)
        
        def select_user():
            selection = listbox.curselection()
            if selection:
                selected_user = listbox.get(selection[0])
                if self.user_manager.save_user_config(selected_user):
                    self.order_model.set_client_name(selected_user)
                    selection_window.destroy()
                    
                    # Update window title
                    parent_window.title(f"Çay Ocağı Sipariş Sistemi - {selected_user}")
                    
                    # Initialize network and load server data
                    print(f"Initializing network for user: {selected_user}")
                    self.initialize_network()
                    
                    messagebox.showinfo("Başarılı", f"Kullanıcı seçimi kaydedildi: {selected_user}")
                else:
                    messagebox.showerror("Hata", "Kullanıcı seçimi kaydedilemedi!")
            else:
                messagebox.showwarning("Uyarı", "Lütfen bir kullanıcı seçin!")
        
        listbox.bind('<Double-Button-1>', lambda e: select_user())
        tk.Button(selection_window, text="Seç", command=select_user, 
                 font=("Arial", 12)).pack(pady=20)
    
    @handle_errors("Showing last orders")
    def show_last_orders(self, count: int = 4):
        try:
            order_log_file = os.path.join(config.files.data_directory, config.files.order_log_file)
            
            if not os.path.exists(order_log_file):
                messagebox.showinfo("Bilgi", "Henüz sipariş geçmişi yok.")
                return
            
            last_orders = []
            with open(order_log_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            for line in reversed(lines):
                try:
                    order_data = json.loads(line)
                    if order_data.get('type') == 'ORDER_CREATED':
                        last_orders.append(order_data)
                        if len(last_orders) == count:
                            break
                except:
                    continue
            
            last_orders.reverse()
            
            if not last_orders:
                messagebox.showinfo("Bilgi", "Sipariş geçmişi bulunamadı.")
                return
            
            # Create display window
            history_window = tk.Toplevel()
            history_window.title(f"Son {count} Sipariş")
            history_window.geometry("600x400")
            
            text_widget = tk.Text(history_window, wrap=tk.WORD, font=("Arial", 10))
            scrollbar = tk.Scrollbar(history_window, command=text_widget.yview)
            text_widget.config(yscrollcommand=scrollbar.set)
            
            text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=10)
            
            for i, order in enumerate(last_orders, 1):
                text_widget.insert(tk.END, f"{i}. Sipariş\n")
                text_widget.insert(tk.END, f"Tarih: {order.get('order_time', '')}\n")
                text_widget.insert(tk.END, f"Sipariş: {order.get('order', '')}\n")
                text_widget.insert(tk.END, f"Not: {order.get('note', '')}\n")
                text_widget.insert(tk.END, f"Toplam: {order.get('total_price', '')}\n")
                text_widget.insert(tk.END, "-" * 50 + "\n\n")
            
            text_widget.config(state=tk.DISABLED)
            
            tk.Button(history_window, text="Kapat", command=history_window.destroy,
                     font=("Arial", 11)).pack(pady=10)
        
        except Exception as e:
            messagebox.showerror("Hata", f"Sipariş geçmişi yüklenirken hata oluştu: {e}")
    
    @handle_errors("Adding frequent order")
    def add_frequent_order(self):
        if self.order_model.is_empty():
            messagebox.showerror("Hata", "Sepet boş. Lütfen önce bir sipariş oluşturun.")
            return
        
        name = simpledialog.askstring("Sık Sipariş Ekle", "Bu sık sipariş için bir isim girin:")
        if name:
            self.frequent_orders_manager.add_frequent_order(name, self.order_model)
            
            # Save to file
            frequent_orders_file = os.path.join(config.files.data_directory, config.files.frequent_orders_file)
            self.frequent_orders_manager.save_to_file(frequent_orders_file)
            
            messagebox.showinfo("Bilgi", f"'{name}' sık siparişlere eklendi.")
    
    @handle_errors("Showing frequent orders")
    def show_frequent_orders(self):
        frequent_orders = self.frequent_orders_manager.get_frequent_orders()
        
        if not frequent_orders:
            messagebox.showinfo("Bilgi", "Henüz sık sipariş yok.")
            return
        
        # Create selection window
        window = tk.Toplevel()
        window.title("Sık Siparişler")
        window.geometry("400x300")
        
        tk.Label(window, text="Sık Siparişler", font=("Arial", 14, "bold")).pack(pady=10)
        
        listbox = tk.Listbox(window, font=("Arial", 12))
        listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        for name in frequent_orders:
            listbox.insert(tk.END, name)
        
        def load_selected_order():
            selection = listbox.curselection()
            if selection:
                name = listbox.get(selection[0])
                success = self.frequent_orders_manager.load_frequent_order(
                    name, self.order_model, self.product_catalog
                )
                if success:
                    window.destroy()
                    messagebox.showinfo("Bilgi", f"'{name}' sık siparişi yüklendi.")
                else:
                    messagebox.showerror("Hata", "Sık sipariş yüklenemedi.")
        
        button_frame = tk.Frame(window)
        button_frame.pack(pady=10)
        
        tk.Button(button_frame, text="Siparişi Yükle", command=load_selected_order,
                 font=("Arial", 11)).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Kapat", command=window.destroy,
                 font=("Arial", 11)).pack(side=tk.LEFT, padx=5)
    
    @handle_errors("Viewing server note")
    def view_server_note(self):
        note = self.network_service.get_server_note()
        
        # Create note window
        note_window = tk.Toplevel()
        note_window.title("Sunucu Notu")
        note_window.geometry("400x300")
        
        text_widget = tk.Text(note_window, wrap=tk.WORD, font=("Arial", 10))
        text_widget.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        text_widget.insert(tk.END, note)
        text_widget.config(state=tk.DISABLED)
        
        tk.Button(note_window, text="Kapat", command=note_window.destroy,
                 font=("Arial", 11)).pack(pady=10)
    
    def change_server_ip(self):
        current_ip = config.network.server_ip
        new_ip = simpledialog.askstring("IP Değiştir", "Yeni IP adresini girin:", 
                                       initialvalue=current_ip)
        if new_ip and new_ip != current_ip:
            config.network.server_ip = new_ip
            # Recreate network service with new IP
            self.network_service = NetworkService(new_ip, config.network.server_port)
            messagebox.showinfo("Bilgi", f"Sunucu IP adresi {new_ip} olarak güncellendi.")
    
    def _load_server_data_async(self):
        """Load server data in background"""
        def load_data():
            try:
                server_data_loaded = self.product_catalog.load_from_server(self.network_service)
                
                if server_data_loaded:
                    # Notify GUI to refresh with server data
                    if hasattr(self, 'menu_update_callback') and self.menu_update_callback:
                        menu_data = {
                            'other_drinks': self.product_catalog.get_other_drinks(),
                            'oralet_flavors': self.product_catalog.get_oralet_flavors()
                        }
                        self.menu_update_callback(menu_data)
                    
                    if hasattr(self, 'stock_update_callback') and self.stock_update_callback:
                        self.stock_update_callback(self.product_catalog.stock)
            except Exception as e:
                print(f"Error loading server data: {e}")
        
        # Run in background thread
        import threading
        thread = threading.Thread(target=load_data, daemon=True)
        thread.start()
    
    def shutdown(self):
        """Cleanup resources"""
        if self.message_listener:
            self.message_listener.stop()
        self.network_service.shutdown()