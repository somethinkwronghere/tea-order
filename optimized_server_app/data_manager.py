# Server Data Management
import json
import os
import random
from typing import Dict, List, Any, Optional
from datetime import datetime

from .config import server_config, ensure_data_directory, get_file_path

class DataManager:
    """Centralized data management for server"""
    
    def __init__(self):
        self.prices: Dict[str, float] = {}
        self.stock: Dict[str, bool] = {}
        self.computers: List[str] = []
        self.computer_colors: Dict[str, str] = {}
        self.other_drinks: List[str] = []
        self.oralet_flavors: List[str] = []
        self.font_settings: Dict[str, int] = {}
        self.server_note: str = ""
        
        # Ensure data directory exists
        ensure_data_directory()
        
        # Load all data
        self.load_all_data()
    
    def load_all_data(self):
        """Load all server data from files"""
        self.load_prices()
        self.load_stock()
        self.load_computers()
        self.load_colors()
        self.load_menu()
        self.load_flavors()
        self.load_font_settings()
        self.load_server_note()
        print("All server data loaded successfully")
    
    def load_prices(self):
        """Load product prices"""
        prices_file = get_file_path(server_config.prices_file)
        try:
            with open(prices_file, 'r', encoding='utf-8') as f:
                self.prices = json.load(f)
            print(f"Loaded {len(self.prices)} prices")
        except FileNotFoundError:
            print("Prices file not found, using defaults")
            self.prices = server_config.default_prices.copy()
            self.save_prices()
        except Exception as e:
            print(f"Error loading prices: {e}")
            self.prices = server_config.default_prices.copy()
    
    def save_prices(self):
        """Save product prices"""
        prices_file = get_file_path(server_config.prices_file)
        try:
            with open(prices_file, 'w', encoding='utf-8') as f:
                json.dump(self.prices, f, indent=4, ensure_ascii=False)
            print("Prices saved successfully")
        except Exception as e:
            print(f"Error saving prices: {e}")
    
    def load_stock(self):
        """Load stock status"""
        stock_file = get_file_path(server_config.stock_file)
        try:
            with open(stock_file, 'r', encoding='utf-8') as f:
                loaded_stock = json.load(f)
            
            # Merge with current prices to ensure all items have stock status
            self.stock = {}
            for item in self.prices:
                self.stock[item] = loaded_stock.get(item, True)
            
            # Add any extra stock items
            for item, status in loaded_stock.items():
                if item not in self.stock:
                    self.stock[item] = status
            
            print(f"Loaded stock for {len(self.stock)} items")
            self.save_stock()  # Save merged stock
        except FileNotFoundError:
            print("Stock file not found, creating defaults")
            self.stock = {item: True for item in self.prices}
            self.save_stock()
        except Exception as e:
            print(f"Error loading stock: {e}")
            self.stock = {item: True for item in self.prices}
    
    def save_stock(self):
        """Save stock status"""
        stock_file = get_file_path(server_config.stock_file)
        try:
            with open(stock_file, 'w', encoding='utf-8') as f:
                json.dump(self.stock, f, indent=4, ensure_ascii=False)
            print("Stock saved successfully")
        except Exception as e:
            print(f"Error saving stock: {e}")
    
    def load_computers(self):
        """Load computer/user list"""
        computers_file = get_file_path(server_config.computers_file)
        try:
            with open(computers_file, 'r', encoding='utf-8') as f:
                self.computers = json.load(f)
            print(f"Loaded {len(self.computers)} computers")
        except FileNotFoundError:
            print("Computers file not found, using defaults")
            self.computers = server_config.default_computers.copy()
            self.save_computers()
        except Exception as e:
            print(f"Error loading computers: {e}")
            self.computers = server_config.default_computers.copy()
    
    def save_computers(self):
        """Save computer/user list"""
        computers_file = get_file_path(server_config.computers_file)
        try:
            with open(computers_file, 'w', encoding='utf-8') as f:
                json.dump(self.computers, f, indent=4, ensure_ascii=False)
            print("Computers saved successfully")
        except Exception as e:
            print(f"Error saving computers: {e}")
    
    def load_colors(self):
        """Load computer colors"""
        colors_file = get_file_path(server_config.colors_file)
        try:
            with open(colors_file, 'r', encoding='utf-8') as f:
                self.computer_colors = json.load(f)
            print(f"Loaded colors for {len(self.computer_colors)} computers")
        except FileNotFoundError:
            print("Colors file not found, generating defaults")
            self.generate_default_colors()
            self.save_colors()
        except Exception as e:
            print(f"Error loading colors: {e}")
            self.generate_default_colors()
    
    def generate_default_colors(self):
        """Generate random colors for computers"""
        self.computer_colors = {}
        for computer in self.computers:
            self.computer_colors[computer] = "#{:06x}".format(random.randint(0, 0xFFFFFF))
    
    def save_colors(self):
        """Save computer colors"""
        colors_file = get_file_path(server_config.colors_file)
        try:
            with open(colors_file, 'w', encoding='utf-8') as f:
                json.dump(self.computer_colors, f, indent=4, ensure_ascii=False)
            print("Colors saved successfully")
        except Exception as e:
            print(f"Error saving colors: {e}")
    
    def load_menu(self):
        """Load menu items (other drinks)"""
        menu_file = get_file_path(server_config.menu_file)
        try:
            with open(menu_file, 'r', encoding='utf-8') as f:
                menu_data = json.load(f)
            self.other_drinks = menu_data.get('other_drinks', server_config.default_other_drinks.copy())
            print(f"Loaded {len(self.other_drinks)} other drinks")
        except FileNotFoundError:
            print("Menu file not found, using defaults")
            self.other_drinks = server_config.default_other_drinks.copy()
            self.save_menu()
        except Exception as e:
            print(f"Error loading menu: {e}")
            self.other_drinks = server_config.default_other_drinks.copy()
        
        # Ensure menu items have prices and stock
        self._sync_menu_with_prices_stock()
    
    def save_menu(self):
        """Save menu items"""
        menu_file = get_file_path(server_config.menu_file)
        try:
            menu_data = {'other_drinks': self.other_drinks}
            with open(menu_file, 'w', encoding='utf-8') as f:
                json.dump(menu_data, f, indent=4, ensure_ascii=False)
            print("Menu saved successfully")
        except Exception as e:
            print(f"Error saving menu: {e}")
    
    def load_flavors(self):
        """Load oralet flavors"""
        flavors_file = get_file_path(server_config.flavors_file)
        try:
            with open(flavors_file, 'r', encoding='utf-8') as f:
                self.oralet_flavors = json.load(f)
            print(f"Loaded {len(self.oralet_flavors)} oralet flavors")
        except FileNotFoundError:
            print("Flavors file not found, using defaults")
            self.oralet_flavors = server_config.default_oralet_flavors.copy()
            self.save_flavors()
        except Exception as e:
            print(f"Error loading flavors: {e}")
            self.oralet_flavors = server_config.default_oralet_flavors.copy()
        
        # Ensure oralet flavors have prices and stock
        self._sync_flavors_with_prices_stock()
    
    def save_flavors(self):
        """Save oralet flavors"""
        flavors_file = get_file_path(server_config.flavors_file)
        try:
            with open(flavors_file, 'w', encoding='utf-8') as f:
                json.dump(self.oralet_flavors, f, indent=4, ensure_ascii=False)
            print("Flavors saved successfully")
        except Exception as e:
            print(f"Error saving flavors: {e}")
    
    def load_font_settings(self):
        """Load font settings"""
        font_file = get_file_path(server_config.font_settings_file)
        try:
            with open(font_file, 'r', encoding='utf-8') as f:
                self.font_settings = json.load(f)
            print("Font settings loaded")
        except FileNotFoundError:
            print("Font settings file not found, using defaults")
            self.font_settings = server_config.default_font_settings.copy()
            self.save_font_settings()
        except Exception as e:
            print(f"Error loading font settings: {e}")
            self.font_settings = server_config.default_font_settings.copy()
    
    def save_font_settings(self):
        """Save font settings"""
        font_file = get_file_path(server_config.font_settings_file)
        try:
            with open(font_file, 'w', encoding='utf-8') as f:
                json.dump(self.font_settings, f, indent=4, ensure_ascii=False)
            print("Font settings saved successfully")
        except Exception as e:
            print(f"Error saving font settings: {e}")
    
    def load_server_note(self):
        """Load server note"""
        note_file = get_file_path(server_config.server_note_file)
        try:
            with open(note_file, 'r', encoding='utf-8') as f:
                note_data = json.load(f)
            self.server_note = note_data.get('note', '')
            print("Server note loaded")
        except FileNotFoundError:
            self.server_note = ""
        except Exception as e:
            print(f"Error loading server note: {e}")
            self.server_note = ""
    
    def save_server_note(self, note: str):
        """Save server note"""
        note_file = get_file_path(server_config.server_note_file)
        try:
            note_data = {'note': note}
            with open(note_file, 'w', encoding='utf-8') as f:
                json.dump(note_data, f, indent=2, ensure_ascii=False)
            self.server_note = note
            print("Server note saved successfully")
        except Exception as e:
            print(f"Error saving server note: {e}")
    
    def _sync_menu_with_prices_stock(self):
        """Sync menu items with prices and stock"""
        changed = False
        for item in self.other_drinks:
            if item not in self.prices:
                self.prices[item] = 0.0
                changed = True
            if item not in self.stock:
                self.stock[item] = True
                changed = True
        
        if changed:
            self.save_prices()
            self.save_stock()
    
    def _sync_flavors_with_prices_stock(self):
        """Sync oralet flavors with prices and stock"""
        changed = False
        for flavor in self.oralet_flavors:
            oralet_name = f"Oralet ({flavor})"
            if oralet_name not in self.prices:
                self.prices[oralet_name] = 1.0
                changed = True
            if oralet_name not in self.stock:
                self.stock[oralet_name] = True
                changed = True
        
        if changed:
            self.save_prices()
            self.save_stock()
    
    def add_computer(self, name: str) -> bool:
        """Add new computer/user"""
        if name and name not in self.computers:
            self.computers.append(name)
            # Generate random color
            self.computer_colors[name] = "#{:06x}".format(random.randint(0, 0xFFFFFF))
            self.save_computers()
            self.save_colors()
            return True
        return False
    
    def remove_computer(self, name: str) -> bool:
        """Remove computer/user"""
        if name in self.computers:
            self.computers.remove(name)
            self.computer_colors.pop(name, None)
            self.save_computers()
            self.save_colors()
            return True
        return False
    
    def update_computer_name(self, old_name: str, new_name: str) -> bool:
        """Update computer name"""
        if old_name in self.computers and new_name not in self.computers:
            index = self.computers.index(old_name)
            self.computers[index] = new_name
            # Move color
            if old_name in self.computer_colors:
                self.computer_colors[new_name] = self.computer_colors.pop(old_name)
            self.save_computers()
            self.save_colors()
            return True
        return False
    
    def add_menu_item(self, item: str) -> bool:
        """Add new menu item"""
        if item and item not in self.other_drinks:
            self.other_drinks.append(item)
            # Add to prices and stock
            if item not in self.prices:
                self.prices[item] = 0.0
            if item not in self.stock:
                self.stock[item] = True
            
            self.save_menu()
            self.save_prices()
            self.save_stock()
            return True
        return False
    
    def remove_menu_item(self, item: str) -> bool:
        """Remove menu item"""
        if item in self.other_drinks:
            self.other_drinks.remove(item)
            self.save_menu()
            return True
        return False
    
    def add_oralet_flavor(self, flavor: str) -> bool:
        """Add new oralet flavor"""
        if flavor and flavor not in self.oralet_flavors:
            self.oralet_flavors.append(flavor)
            # Add to prices and stock
            oralet_name = f"Oralet ({flavor})"
            if oralet_name not in self.prices:
                self.prices[oralet_name] = 1.0
            if oralet_name not in self.stock:
                self.stock[oralet_name] = True
            
            self.save_flavors()
            self.save_prices()
            self.save_stock()
            return True
        return False
    
    def remove_oralet_flavor(self, flavor: str) -> bool:
        """Remove oralet flavor"""
        if flavor in self.oralet_flavors:
            self.oralet_flavors.remove(flavor)
            # Remove from prices and stock
            oralet_name = f"Oralet ({flavor})"
            self.prices.pop(oralet_name, None)
            self.stock.pop(oralet_name, None)
            
            self.save_flavors()
            self.save_prices()
            self.save_stock()
            return True
        return False
    
    def update_price(self, item: str, price: float) -> bool:
        """Update item price"""
        try:
            if price < 0:
                return False
            self.prices[item] = price
            self.save_prices()
            return True
        except Exception as e:
            print(f"Error updating price for {item}: {e}")
            return False
    
    def update_stock(self, item: str, in_stock: bool) -> bool:
        """Update item stock status"""
        try:
            self.stock[item] = in_stock
            self.save_stock()
            return True
        except Exception as e:
            print(f"Error updating stock for {item}: {e}")
            return False
    
    def get_menu_data(self) -> Dict[str, List[str]]:
        """Get menu data for broadcasting"""
        return {
            'other_drinks': self.other_drinks,
            'oralet_flavors': self.oralet_flavors
        }
    
    def log_order(self, order_data: Dict[str, Any]):
        """Log order to file"""
        log_file = get_file_path(server_config.order_log_file)
        try:
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(order_data, ensure_ascii=False) + '\n')
        except Exception as e:
            print(f"Error logging order: {e}")

# Global data manager instance
data_manager = DataManager()