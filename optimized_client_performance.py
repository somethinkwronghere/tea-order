# Optimized performance solution
class PerformanceOptimizer:
    def __init__(self):
        self.last_cart_hash = None
        self.last_note_hash = None
        self.update_needed = False
    
    def mark_update_needed(self):
        self.update_needed = True
    
    def update_widgets_optimized(self, callbacks, root, refresh_rate_ms):
        """Sadece değişiklik olduğunda güncelle"""
        current_cart_hash = hash(str(cart_items))
        current_note_hash = hash(gui.note_text.get('1.0', 'end-1c'))
        
        if (self.update_needed or 
            current_cart_hash != self.last_cart_hash or 
            current_note_hash != self.last_note_hash):
            
            callbacks["update_total_price"]()
            callbacks["update_char_count"]()
            
            self.last_cart_hash = current_cart_hash
            self.last_note_hash = current_note_hash
            self.update_needed = False
        
        root.after(refresh_rate_ms, lambda: self.update_widgets_optimized(callbacks, root, refresh_rate_ms))

# Event-driven updates yerine polling
class EventDrivenUpdater:
    def __init__(self):
        self.observers = []
    
    def add_observer(self, callback):
        self.observers.append(callback)
    
    def notify_observers(self):
        for callback in self.observers:
            callback()
    
    def update_cart(self, item_type, quantity=1):
        # Mevcut update_cart logic
        if item_type in cart_items:
            cart_items[item_type]["quantity"] += quantity
        else:
            cart_items[item_type] = {"price": product_prices[item_type], "quantity": quantity}
        
        # Observers'ı bilgilendir
        self.notify_observers()