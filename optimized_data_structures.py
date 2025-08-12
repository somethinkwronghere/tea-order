# Optimized data structures
from collections import defaultdict, OrderedDict
from dataclasses import dataclass
from typing import Dict, List, Optional
import time

@dataclass
class CartItem:
    """Type-safe cart item representation"""
    name: str
    price: float
    quantity: int
    added_at: float = None
    
    def __post_init__(self):
        if self.added_at is None:
            self.added_at = time.time()
    
    @property
    def total_price(self) -> float:
        return self.price * self.quantity

class OptimizedCart:
    """Memory-efficient cart with O(1) operations"""
    
    def __init__(self):
        self._items: Dict[str, CartItem] = OrderedDict()
        self._total_cache: Optional[float] = None
        self._dirty = False
    
    def add_item(self, name: str, price: float, quantity: int = 1):
        """O(1) item addition"""
        if name in self._items:
            self._items[name].quantity += quantity
        else:
            self._items[name] = CartItem(name, price, quantity)
        
        self._invalidate_cache()
    
    def remove_item(self, name: str) -> bool:
        """O(1) item removal"""
        if name in self._items:
            del self._items[name]
            self._invalidate_cache()
            return True
        return False
    
    def clear(self):
        """O(1) clear operation"""
        self._items.clear()
        self._invalidate_cache()
    
    @property
    def total_price(self) -> float:
        """Cached total calculation"""
        if self._total_cache is None or self._dirty:
            self._total_cache = sum(item.total_price for item in self._items.values())
            self._dirty = False
        return self._total_cache
    
    def _invalidate_cache(self):
        self._dirty = True
    
    def get_display_items(self) -> List[str]:
        """Optimized display format"""
        return [f"{item.quantity} x {item.name}" for item in self._items.values()]
    
    def __len__(self) -> int:
        return len(self._items)
    
    def __bool__(self) -> bool:
        return bool(self._items)

# Server-side optimizations
class OptimizedOrderManager:
    """Efficient order management with indexing"""
    
    def __init__(self, max_orders: int = 100):
        self.orders = deque(maxlen=max_orders)
        self.active_orders: Dict[str, dict] = {}
        self.client_index: Dict[str, List[str]] = defaultdict(list)  # client -> order_ids
        self.time_index: Dict[str, str] = {}  # time -> order_id
    
    def add_order(self, order_id: str, client_name: str, order_data: dict):
        """O(1) order addition with indexing"""
        self.active_orders[order_id] = order_data
        self.client_index[client_name].append(order_id)
        self.time_index[order_data['order_time']] = order_id
        self.orders.append(order_data)
    
    def remove_order(self, order_id: str) -> bool:
        """O(1) order removal with cleanup"""
        if order_id not in self.active_orders:
            return False
        
        order_data = self.active_orders[order_id]
        client_name = order_data['client_name']
        order_time = order_data['order_time']
        
        # Cleanup indexes
        del self.active_orders[order_id]
        if client_name in self.client_index:
            self.client_index[client_name].remove(order_id)
        if order_time in self.time_index:
            del self.time_index[order_time]
        
        return True
    
    def get_client_orders(self, client_name: str) -> List[dict]:
        """O(k) where k is number of client orders"""
        order_ids = self.client_index.get(client_name, [])
        return [self.active_orders[oid] for oid in order_ids if oid in self.active_orders]