# Business Logic Models
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum
import time
import json
import os

from .error_handling import handle_errors, DataValidationError, ErrorSeverity

class Observer(ABC):
    @abstractmethod
    def update(self, event_type: str, data: Any) -> None:
        pass

class Subject:
    def __init__(self):
        self._observers: List[Observer] = []
    
    def attach(self, observer: Observer) -> None:
        self._observers.append(observer)
    
    def detach(self, observer: Observer) -> None:
        if observer in self._observers:
            self._observers.remove(observer)
    
    def notify(self, event_type: str, data: Any = None) -> None:
        for observer in self._observers:
            try:
                observer.update(event_type, data)
            except Exception as e:
                print(f"Observer error: {e}")

@dataclass
class OrderItem:
    name: str
    price: float
    quantity: int = 1
    added_at: float = None
    
    def __post_init__(self):
        if self.added_at is None:
            self.added_at = time.time()
    
    @property
    def total_price(self) -> float:
        return self.price * self.quantity
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'price': self.price,
            'quantity': self.quantity,
            'added_at': self.added_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'OrderItem':
        return cls(
            name=data['name'],
            price=data['price'],
            quantity=data['quantity'],
            added_at=data.get('added_at')
        )

class OrderModel(Subject):
    def __init__(self):
        super().__init__()
        self._items: Dict[str, OrderItem] = {}
        self._note: str = ""
        self._client_name: str = ""
        self._total_cache: Optional[float] = None
        self._dirty = False
    
    @handle_errors("Adding item to order")
    def add_item(self, name: str, price: float, quantity: int = 1) -> None:
        if not name or not isinstance(name, str):
            raise DataValidationError(
                "Invalid item name",
                severity=ErrorSeverity.LOW,
                user_message="Ürün adı geçersiz"
            )
        
        if price < 0:
            raise DataValidationError(
                "Invalid price",
                severity=ErrorSeverity.LOW,
                user_message="Fiyat negatif olamaz"
            )
        
        if quantity <= 0:
            raise DataValidationError(
                "Invalid quantity",
                severity=ErrorSeverity.LOW,
                user_message="Miktar pozitif olmalı"
            )
        
        if name in self._items:
            self._items[name].quantity += quantity
        else:
            self._items[name] = OrderItem(name, price, quantity)
        
        self._invalidate_cache()
        self.notify("item_added", {"name": name, "quantity": quantity})
        self.notify("total_changed", self.get_total_price())
    
    @handle_errors("Removing item from order")
    def remove_item(self, name: str) -> bool:
        if name in self._items:
            del self._items[name]
            self._invalidate_cache()
            self.notify("item_removed", {"name": name})
            self.notify("total_changed", self.get_total_price())
            return True
        return False
    
    def clear_items(self) -> None:
        self._items.clear()
        self._invalidate_cache()
        self.notify("items_cleared", None)
        self.notify("total_changed", 0.0)  # Toplam sıfırlandı
        self.notify("total_changed", 0.0)
    
    @handle_errors("Setting order note")
    def set_note(self, note: str) -> None:
        if len(note) > 120:
            raise DataValidationError(
                "Note too long",
                severity=ErrorSeverity.LOW,
                user_message="Not 120 karakteri geçemez"
            )
        
        if note.count('\n') > 2:
            raise DataValidationError(
                "Too many lines in note",
                severity=ErrorSeverity.LOW,
                user_message="Not en fazla 3 satır olabilir"
            )
        
        self._note = note
        self.notify("note_changed", note)
    
    def set_client_name(self, name: str) -> None:
        self._client_name = name
        self.notify("client_changed", name)
    
    def get_total_price(self) -> float:
        if self._total_cache is None or self._dirty:
            self._total_cache = sum(item.total_price for item in self._items.values())
            self._dirty = False
        return self._total_cache
    
    def get_items(self) -> List[OrderItem]:
        return list(self._items.values())
    
    def get_item_by_name(self, name: str) -> Optional[OrderItem]:
        return self._items.get(name)
    
    def is_empty(self) -> bool:
        return len(self._items) == 0
    
    def get_item_count(self) -> int:
        return sum(item.quantity for item in self._items.values())
    
    def to_order_string(self) -> str:
        return "\n".join([f"{item.quantity} x {item.name}" for item in self._items.values()])
    
    def get_note(self) -> str:
        return self._note
    
    def get_client_name(self) -> str:
        return self._client_name
    
    def _invalidate_cache(self):
        self._dirty = True
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'items': [item.to_dict() for item in self._items.values()],
            'note': self._note,
            'client_name': self._client_name,
            'total_price': self.get_total_price(),
            'created_at': time.time()
        }
    
    def from_dict(self, data: Dict[str, Any]) -> None:
        self.clear_items()
        
        for item_data in data.get('items', []):
            item = OrderItem.from_dict(item_data)
            self._items[item.name] = item
        
        self._note = data.get('note', '')
        self._client_name = data.get('client_name', '')
        self._invalidate_cache()
        
        self.notify("order_loaded", data)

class ProductCatalog:
    def __init__(self):
        self.prices: Dict[str, float] = {}
        self.stock: Dict[str, bool] = {}
        self.menu_items: Dict[str, List[str]] = {
            'other_drinks': [],
            'oralet_flavors': []
        }
        # Load data from JSON files first, then update from server if available
        self._load_from_json_files()
        if not self.menu_items['oralet_flavors']:
            self._load_default_data()
    
    def _load_default_data(self):
        # Default prices
        self.prices.update({
            "Çay": 1,
            "Büyük Çay": 2,
            "Açık Çay": 1,
            "Açık Büyük Çay": 2,
            "Kahve (sade)": 4,
            "Kahve (orta)": 4,
            "Kahve (şekerli)": 4,
            "Duble Kahve (sade)": 8,
            "Duble Kahve (orta)": 8,
            "Duble Kahve (şekerli)": 8,
            "Duble Az Telveli Kahve (sade)": 5,
            "Duble Az Telveli Kahve (orta)": 5,
            "Duble Az Telveli Kahve (şekerli)": 5,
            "Madensuyu": 5,
            "Meyveli Madensuyu": 6,
            "Sıcak Su": 1,
            "Su": 1,
            "Ihlamur": 1,
            "Büyük Ihlamur": 2,
            "Kış Çayı": 1
        })
        
        # Default stock (all available)
        for item in self.prices:
            self.stock[item] = True
        
        # Default menu items
        self.menu_items['other_drinks'] = [
            "Meyveli Madensuyu",
            "Madensuyu",
            "Sıcak Su",
            "Su",
            "Kış Çayı",
            "Ihlamur",
            "Büyük Ihlamur",
        ]
        
        self.menu_items['oralet_flavors'] = [
            "portakal",
            "kuşburnu",
            "elma",
            "kiwi",
            "karadut",
            "atom",
        ]
        
        # Add oralet prices
        for flavor in self.menu_items['oralet_flavors']:
            oralet_name = f"Oralet ({flavor})"
            self.prices[oralet_name] = 1
            self.stock[oralet_name] = True
    
    def get_price(self, item_name: str) -> Optional[float]:
        return self.prices.get(item_name)
    
    def is_in_stock(self, item_name: str) -> bool:
        return self.stock.get(item_name, False)
    
    def update_prices(self, new_prices: Dict[str, float]) -> None:
        self.prices.update(new_prices)
        self._save_to_json_files()  # Save to JSON after update
    
    def update_stock(self, new_stock: Dict[str, bool]) -> None:
        self.stock.update(new_stock)
        self._save_to_json_files()  # Save to JSON after update
    
    def update_menu(self, menu_data: Dict[str, List[str]]) -> None:
        if 'other_drinks' in menu_data:
            self.menu_items['other_drinks'] = menu_data['other_drinks']
            
        if 'oralet_flavors' in menu_data:
            self.menu_items['oralet_flavors'] = menu_data['oralet_flavors']
            # Update oralet prices
            for flavor in menu_data['oralet_flavors']:
                oralet_name = f"Oralet ({flavor})"
                if oralet_name not in self.prices:
                    self.prices[oralet_name] = 1.0
                if oralet_name not in self.stock:
                    self.stock[oralet_name] = True
                    
        self._save_to_json_files()  # Save to JSON after update
    
    def get_other_drinks(self) -> List[str]:
        return self.menu_items['other_drinks'].copy()
    
    def get_oralet_flavors(self) -> List[str]:
        return self.menu_items['oralet_flavors'].copy()
    
    def get_all_items(self) -> List[str]:
        return list(self.prices.keys())
    
    def _load_from_json_files(self):
        """Load data from JSON files"""
        try:
            from .config import config
            data_dir = config.files.data_directory
            
            # Load menu items (oralet flavors and other drinks)
            menu_file = os.path.join(data_dir, 'menu_items.json')
            if os.path.exists(menu_file):
                with open(menu_file, 'r', encoding='utf-8') as f:
                    menu_data = json.load(f)
                    self.menu_items.update(menu_data)
                    print(f"Loaded menu items from JSON: {self.menu_items}")
            
            # Load prices
            prices_file = os.path.join(data_dir, 'prices.json')
            if os.path.exists(prices_file):
                with open(prices_file, 'r', encoding='utf-8') as f:
                    self.prices = json.load(f)
                    print(f"Loaded prices from JSON: {len(self.prices)} items")
            
            # Load stock
            stock_file = os.path.join(data_dir, 'stock.json')
            if os.path.exists(stock_file):
                with open(stock_file, 'r', encoding='utf-8') as f:
                    self.stock = json.load(f)
                    print(f"Loaded stock from JSON: {len(self.stock)} items")
            
            # If no JSON data, create default files
            if not self.menu_items['oralet_flavors'] and not self.prices:
                self._create_default_json_files()
                
        except Exception as e:
            print(f"Error loading from JSON files: {e}")
            self._create_default_json_files()
    
    def _create_default_json_files(self):
        """Create default JSON files with initial data"""
        try:
            from .config import config
            data_dir = config.files.data_directory
            os.makedirs(data_dir, exist_ok=True)
            
            # Default menu items
            default_menu = {
                'oralet_flavors': ['portakal', 'kuşburnu', 'elma', 'kiwi', 'karadut', 'atom'],
                'other_drinks': ['Meyveli Madensuyu', 'Madensuyu', 'Sıcak Su', 'Su', 'Kış Çayı', 'Ihlamur', 'Büyük Ihlamur']
            }
            
            # Default prices
            default_prices = {
                "Çay": 1.0, "Büyük Çay": 2.0, "Açık Çay": 1.0, "Açık Büyük Çay": 2.0,
                "Kahve (sade)": 4.0, "Kahve (orta)": 4.0, "Kahve (şekerli)": 4.0,
                "Duble Kahve (sade)": 8.0, "Duble Kahve (orta)": 8.0, "Duble Kahve (şekerli)": 8.0,
                "Duble Az Telveli Kahve (sade)": 5.0, "Duble Az Telveli Kahve (orta)": 5.0, "Duble Az Telveli Kahve (şekerli)": 5.0,
                "Madensuyu": 5.0, "Meyveli Madensuyu": 6.0, "Sıcak Su": 1.0, "Su": 1.0,
                "Ihlamur": 1.0, "Büyük Ihlamur": 2.0, "Kış Çayı": 1.0
            }
            
            # Add oralet prices
            for flavor in default_menu['oralet_flavors']:
                default_prices[f"Oralet ({flavor})"] = 1.0
            
            # Default stock (all available)
            default_stock = {item: True for item in default_prices.keys()}
            
            # Save to JSON files
            with open(os.path.join(data_dir, 'menu_items.json'), 'w', encoding='utf-8') as f:
                json.dump(default_menu, f, ensure_ascii=False, indent=2)
            
            with open(os.path.join(data_dir, 'prices.json'), 'w', encoding='utf-8') as f:
                json.dump(default_prices, f, ensure_ascii=False, indent=2)
            
            with open(os.path.join(data_dir, 'stock.json'), 'w', encoding='utf-8') as f:
                json.dump(default_stock, f, ensure_ascii=False, indent=2)
            
            # Load the created data
            self.menu_items = default_menu
            self.prices = default_prices
            self.stock = default_stock
            
            print("Created default JSON files with initial data")
            
        except Exception as e:
            print(f"Error creating default JSON files: {e}")
            # Fallback to in-memory defaults
            self._load_default_data()
    
    def _save_to_json_files(self):
        """Save current data to JSON files"""
        try:
            from .config import config
            data_dir = config.files.data_directory
            os.makedirs(data_dir, exist_ok=True)
            
            # Save menu items
            with open(os.path.join(data_dir, 'menu_items.json'), 'w', encoding='utf-8') as f:
                json.dump(self.menu_items, f, ensure_ascii=False, indent=2)
            
            # Save prices
            with open(os.path.join(data_dir, 'prices.json'), 'w', encoding='utf-8') as f:
                json.dump(self.prices, f, ensure_ascii=False, indent=2)
            
            # Save stock
            with open(os.path.join(data_dir, 'stock.json'), 'w', encoding='utf-8') as f:
                json.dump(self.stock, f, ensure_ascii=False, indent=2)
            
            print("Data saved to JSON files")
            
        except Exception as e:
            print(f"Error saving to JSON files: {e}")
    
    def load_from_server(self, network_service) -> bool:
        """Load data from server, return True if successful"""
        try:
            print("Loading data from server...")
            server_data_loaded = False
            
            # Get menu data
            menu_data = network_service.get_menu_data()
            if menu_data:
                print(f"Received menu data: {menu_data}")
                self.update_menu(menu_data)
                server_data_loaded = True
            
            # Get prices data
            prices_data = network_service.get_prices_data()
            if prices_data:
                print(f"Received prices data: {prices_data}")
                self.update_prices(prices_data)
                server_data_loaded = True
            
            # Get stock data
            stock_data = network_service.get_stock_data()
            if stock_data:
                print(f"Received stock data: {stock_data}")
                self.update_stock(stock_data)
                server_data_loaded = True
            
            return server_data_loaded
            
        except Exception as e:
            print(f"Failed to load data from server: {e}")
            return False

class FrequentOrdersManager:
    def __init__(self):
        self.frequent_orders: Dict[str, Dict[str, Any]] = {}
    
    @handle_errors("Adding frequent order")
    def add_frequent_order(self, name: str, order_model: OrderModel) -> None:
        if not name or not isinstance(name, str):
            raise DataValidationError(
                "Invalid order name",
                severity=ErrorSeverity.LOW,
                user_message="Geçerli bir isim girin"
            )
        
        if order_model.is_empty():
            raise DataValidationError(
                "Empty order",
                severity=ErrorSeverity.LOW,
                user_message="Boş sipariş kaydedilemez"
            )
        
        self.frequent_orders[name] = {
            'items': {item.name: item.quantity for item in order_model.get_items()},
            'note': order_model.get_note(),
            'created_at': time.time()
        }
    
    def get_frequent_orders(self) -> Dict[str, Dict[str, Any]]:
        return self.frequent_orders.copy()
    
    def load_frequent_order(self, name: str, order_model: OrderModel, product_catalog: ProductCatalog) -> bool:
        if name not in self.frequent_orders:
            return False
        
        order_data = self.frequent_orders[name]
        order_model.clear_items()
        
        # Add items
        for item_name, quantity in order_data['items'].items():
            price = product_catalog.get_price(item_name)
            if price is not None:
                order_model.add_item(item_name, price, quantity)
        
        # Set note
        order_model.set_note(order_data.get('note', ''))
        
        return True
    
    def remove_frequent_order(self, name: str) -> bool:
        if name in self.frequent_orders:
            del self.frequent_orders[name]
            return True
        return False
    
    def save_to_file(self, file_path: str) -> None:
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(self.frequent_orders, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Failed to save frequent orders: {e}")
    
    def load_from_file(self, file_path: str) -> None:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                self.frequent_orders = json.load(f)
        except FileNotFoundError:
            pass  # File doesn't exist yet
        except Exception as e:
            print(f"Failed to load frequent orders: {e}")

# Global instances
product_catalog = ProductCatalog()
frequent_orders_manager = FrequentOrdersManager()