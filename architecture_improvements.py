# Improved architecture with design patterns
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass
from enum import Enum
import tkinter as tk
from tkinter import messagebox

# Observer Pattern for GUI updates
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
        self._observers.remove(observer)
    
    def notify(self, event_type: str, data: Any = None) -> None:
        for observer in self._observers:
            observer.update(event_type, data)

# Model classes (Business Logic)
@dataclass
class OrderItem:
    name: str
    price: float
    quantity: int = 1
    
    @property
    def total_price(self) -> float:
        return self.price * self.quantity

class OrderModel(Subject):
    """Business logic for orders - no GUI dependencies"""
    
    def __init__(self):
        super().__init__()
        self._items: Dict[str, OrderItem] = {}
        self._note: str = ""
        self._client_name: str = ""
    
    def add_item(self, name: str, price: float, quantity: int = 1) -> None:
        if name in self._items:
            self._items[name].quantity += quantity
        else:
            self._items[name] = OrderItem(name, price, quantity)
        
        self.notify("item_added", {"name": name, "quantity": quantity})
        self.notify("total_changed", self.get_total_price())
    
    def remove_item(self, name: str) -> bool:
        if name in self._items:
            del self._items[name]
            self.notify("item_removed", {"name": name})
            self.notify("total_changed", self.get_total_price())
            return True
        return False
    
    def clear_items(self) -> None:
        self._items.clear()
        self.notify("items_cleared", None)
        self.notify("total_changed", 0.0)
    
    def set_note(self, note: str) -> None:
        if len(note) > 120:
            raise ValueError("Not 120 karakteri geçemez")
        if note.count('\n') > 2:
            raise ValueError("Not en fazla 3 satır olabilir")
        
        self._note = note
        self.notify("note_changed", note)
    
    def get_total_price(self) -> float:
        return sum(item.total_price for item in self._items.values())
    
    def get_items(self) -> List[OrderItem]:
        return list(self._items.values())
    
    def is_empty(self) -> bool:
        return len(self._items) == 0
    
    def to_order_string(self) -> str:
        return "\n".join([f"{item.quantity} x {item.name}" for item in self._items.values()])

# Command Pattern for actions
class Command(ABC):
    @abstractmethod
    def execute(self) -> Any:
        pass
    
    @abstractmethod
    def undo(self) -> Any:
        pass

class AddItemCommand(Command):
    def __init__(self, order_model: OrderModel, name: str, price: float, quantity: int = 1):
        self.order_model = order_model
        self.name = name
        self.price = price
        self.quantity = quantity
        self.executed = False
    
    def execute(self) -> Any:
        self.order_model.add_item(self.name, self.price, self.quantity)
        self.executed = True
    
    def undo(self) -> Any:
        if self.executed:
            # Remove the exact quantity we added
            if self.name in self.order_model._items:
                item = self.order_model._items[self.name]
                if item.quantity <= self.quantity:
                    self.order_model.remove_item(self.name)
                else:
                    item.quantity -= self.quantity
                    self.order_model.notify("item_updated", {"name": self.name})

class CommandInvoker:
    def __init__(self):
        self.history: List[Command] = []
        self.current_index = -1
    
    def execute_command(self, command: Command) -> Any:
        # Remove any commands after current index (for redo functionality)
        self.history = self.history[:self.current_index + 1]
        
        result = command.execute()
        self.history.append(command)
        self.current_index += 1
        
        # Limit history size
        if len(self.history) > 50:
            self.history.pop(0)
            self.current_index -= 1
        
        return result
    
    def undo(self) -> bool:
        if self.current_index >= 0:
            command = self.history[self.current_index]
            command.undo()
            self.current_index -= 1
            return True
        return False
    
    def redo(self) -> bool:
        if self.current_index < len(self.history) - 1:
            self.current_index += 1
            command = self.history[self.current_index]
            command.execute()
            return True
        return False

# View classes (GUI)
class OrderView(Observer):
    """GUI view for orders - observes OrderModel"""
    
    def __init__(self, parent: tk.Widget, order_model: OrderModel, command_invoker: CommandInvoker):
        self.parent = parent
        self.order_model = order_model
        self.command_invoker = command_invoker
        
        # GUI components
        self.cart_listbox: Optional[tk.Listbox] = None
        self.total_label: Optional[tk.Label] = None
        self.note_text: Optional[tk.Text] = None
        
        # Attach to model
        self.order_model.attach(self)
        
        self.create_widgets()
    
    def create_widgets(self):
        """Create GUI components"""
        # Cart display
        cart_frame = tk.Frame(self.parent)
        cart_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(cart_frame, text="Sepetim", font=("Arial", 12, "bold")).pack()
        
        self.cart_listbox = tk.Listbox(cart_frame, font=("Arial", 10))
        self.cart_listbox.pack(fill=tk.BOTH, expand=True)
        
        # Buttons
        button_frame = tk.Frame(cart_frame)
        button_frame.pack(fill=tk.X)
        
        tk.Button(button_frame, text="Seçili Sil", 
                 command=self.remove_selected_item).pack(side=tk.LEFT)
        tk.Button(button_frame, text="Temizle", 
                 command=self.clear_cart).pack(side=tk.LEFT)
        tk.Button(button_frame, text="Geri Al", 
                 command=self.undo_action).pack(side=tk.LEFT)
        
        # Total
        self.total_label = tk.Label(cart_frame, text="Toplam: 0.00 ₺", 
                                   font=("Arial", 12, "bold"))
        self.total_label.pack()
        
        # Note
        note_frame = tk.Frame(self.parent)
        note_frame.pack(fill=tk.X)
        
        tk.Label(note_frame, text="Sipariş Notu").pack()
        self.note_text = tk.Text(note_frame, height=3)
        self.note_text.pack(fill=tk.X)
        self.note_text.bind('<KeyRelease>', self.on_note_changed)
    
    def update(self, event_type: str, data: Any) -> None:
        """Observer pattern - react to model changes"""
        if event_type == "item_added":
            self.refresh_cart_display()
        elif event_type == "item_removed":
            self.refresh_cart_display()
        elif event_type == "items_cleared":
            self.refresh_cart_display()
        elif event_type == "total_changed":
            self.update_total_display(data)
        elif event_type == "note_changed":
            self.update_note_display(data)
    
    def refresh_cart_display(self):
        """Update cart listbox"""
        if not self.cart_listbox:
            return
        
        self.cart_listbox.delete(0, tk.END)
        for item in self.order_model.get_items():
            self.cart_listbox.insert(tk.END, f"{item.quantity} x {item.name}")
    
    def update_total_display(self, total: float):
        """Update total price label"""
        if self.total_label:
            self.total_label.config(text=f"Toplam: {total:.2f} ₺")
    
    def update_note_display(self, note: str):
        """Update note text widget"""
        if self.note_text and self.note_text.get('1.0', 'end-1c') != note:
            self.note_text.delete('1.0', tk.END)
            self.note_text.insert('1.0', note)
    
    def remove_selected_item(self):
        """Remove selected item from cart"""
        if not self.cart_listbox:
            return
        
        selection = self.cart_listbox.curselection()
        if selection:
            item_text = self.cart_listbox.get(selection[0])
            # Parse "quantity x name" format
            if ' x ' in item_text:
                item_name = item_text.split(' x ', 1)[1]
                self.order_model.remove_item(item_name)
    
    def clear_cart(self):
        """Clear all items from cart"""
        self.order_model.clear_items()
    
    def undo_action(self):
        """Undo last action"""
        self.command_invoker.undo()
    
    def on_note_changed(self, event=None):
        """Handle note text changes"""
        if self.note_text:
            note = self.note_text.get('1.0', 'end-1c')
            try:
                self.order_model.set_note(note)
            except ValueError as e:
                messagebox.showwarning("Uyarı", str(e))

# Controller class
class OrderController:
    """Controller - coordinates between Model and View"""
    
    def __init__(self):
        self.model = OrderModel()
        self.command_invoker = CommandInvoker()
        self.view: Optional[OrderView] = None
        self.network_service: Optional['NetworkService'] = None
    
    def set_view(self, parent: tk.Widget) -> OrderView:
        """Initialize and return view"""
        self.view = OrderView(parent, self.model, self.command_invoker)
        return self.view
    
    def set_network_service(self, network_service: 'NetworkService'):
        """Inject network service dependency"""
        self.network_service = network_service
    
    def add_item(self, name: str, price: float, quantity: int = 1):
        """Add item to order using command pattern"""
        command = AddItemCommand(self.model, name, price, quantity)
        self.command_invoker.execute_command(command)
    
    def send_order(self) -> bool:
        """Send order to server"""
        if self.model.is_empty():
            messagebox.showerror("Hata", "Sepetiniz boş!")
            return False
        
        if not self.network_service:
            messagebox.showerror("Hata", "Ağ servisi mevcut değil!")
            return False
        
        try:
            order_data = {
                'items': self.model.to_order_string(),
                'note': self.model._note,
                'total': self.model.get_total_price()
            }
            
            success = self.network_service.send_order(order_data)
            if success:
                self.model.clear_items()
                self.model.set_note("")
                messagebox.showinfo("Başarılı", "Sipariş gönderildi!")
            
            return success
        
        except Exception as e:
            messagebox.showerror("Hata", f"Sipariş gönderilemedi: {e}")
            return False

# Factory Pattern for creating components
class ComponentFactory:
    """Factory for creating application components"""
    
    @staticmethod
    def create_order_system(parent: tk.Widget) -> OrderController:
        """Create complete order system"""
        controller = OrderController()
        controller.set_view(parent)
        return controller
    
    @staticmethod
    def create_network_service(server_ip: str, port: int) -> 'NetworkService':
        """Create network service"""
        return NetworkService(server_ip, port)

# Usage example:
def create_modern_client_app():
    """Example of using the new architecture"""
    root = tk.Tk()
    root.title("Modern Çay Ocağı Sistemi")
    
    # Create order system using factory
    order_controller = ComponentFactory.create_order_system(root)
    
    # Create network service
    network_service = ComponentFactory.create_network_service("192.168.1.107", 12345)
    order_controller.set_network_service(network_service)
    
    # Add some test items
    order_controller.add_item("Çay", 1.0, 2)
    order_controller.add_item("Kahve", 4.0, 1)
    
    return root, order_controller