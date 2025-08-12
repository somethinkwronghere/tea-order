#!/usr/bin/env python3
"""
Test GUI clearing functionality
"""

import tkinter as tk
from optimized_client_app.models import OrderModel
from optimized_client_app.gui import OrderView

def test_gui_clear():
    """Test GUI clearing"""
    print("=== Testing GUI Clear ===")
    
    # Create root window
    root = tk.Tk()
    root.title("GUI Clear Test")
    root.geometry("400x300")
    
    # Create order model
    order_model = OrderModel()
    
    # Create order view
    order_view = OrderView(root, order_model)
    order_view.pack(fill=tk.BOTH, expand=True)
    
    # Add some items
    print("Adding items...")
    order_model.add_item("Çay", 2.5, 2)
    order_model.add_item("Kahve", 5.0, 1)
    
    print(f"Total: {order_model.get_total_price()}")
    
    # Add clear button for testing
    def clear_order():
        print("Clearing order...")
        order_model.clear_items()
        order_model.set_note("")
        print(f"Total after clear: {order_model.get_total_price()}")
    
    clear_btn = tk.Button(root, text="Clear Order", command=clear_order)
    clear_btn.pack(pady=10)
    
    # Add quit button
    quit_btn = tk.Button(root, text="Quit", command=root.quit)
    quit_btn.pack(pady=5)
    
    print("GUI test window opened. Click 'Clear Order' to test clearing.")
    root.mainloop()

if __name__ == "__main__":
    test_gui_clear()