#!/usr/bin/env python3
"""
Test order clearing functionality
"""

from optimized_client_app.models import OrderModel

class TestObserver:
    def __init__(self):
        self.events = []
    
    def update(self, event_type: str, data):
        self.events.append((event_type, data))
        print(f"Event: {event_type}, Data: {data}")

def test_order_clear():
    """Test order clearing"""
    print("=== Testing Order Clear ===")
    
    # Create order model
    order_model = OrderModel()
    
    # Add observer
    observer = TestObserver()
    order_model.attach(observer)
    
    # Add some items
    print("\n1. Adding items...")
    order_model.add_item("Çay", 2.5, 2)
    order_model.add_item("Kahve", 5.0, 1)
    
    print(f"Total before clear: {order_model.get_total_price()}")
    print(f"Items count: {len(order_model.get_items())}")
    
    # Clear items
    print("\n2. Clearing items...")
    order_model.clear_items()
    
    print(f"Total after clear: {order_model.get_total_price()}")
    print(f"Items count: {len(order_model.get_items())}")
    
    # Check events
    print("\n3. Events received:")
    for event_type, data in observer.events:
        print(f"  - {event_type}: {data}")
    
    # Check if total_changed event was sent with 0.0
    total_events = [e for e in observer.events if e[0] == "total_changed"]
    print(f"\nTotal changed events: {len(total_events)}")
    
    if total_events:
        last_total_event = total_events[-1]
        print(f"Last total event: {last_total_event}")
        
        if last_total_event[1] == 0.0:
            print("✅ Total correctly reset to 0.0")
        else:
            print(f"❌ Total not reset correctly: {last_total_event[1]}")
    else:
        print("❌ No total_changed events found")

if __name__ == "__main__":
    test_order_clear()