#!/usr/bin/env python3
"""
Test total label color reset
"""

import tkinter as tk
from optimized_client_app.models import OrderModel
from optimized_client_app.gui import OrderView, COLORS

def test_total_color():
    """Test total label color reset"""
    print("=== Testing Total Label Color Reset ===")
    
    # Create root window
    root = tk.Tk()
    root.title("Total Color Test")
    root.geometry("500x400")
    root.configure(bg=COLORS['background'])
    
    # Create order model
    order_model = OrderModel()
    
    # Create order view
    order_view = OrderView(root, order_model)
    order_view.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
    
    # Attach observer
    order_model.attach(order_view)
    
    # Control buttons
    button_frame = tk.Frame(root, bg=COLORS['background'])
    button_frame.pack(pady=10)
    
    def add_item():
        print("Adding item...")
        order_model.add_item("Test Çay", 2.5, 1)
        print(f"Total: {order_model.get_total_price()}")
    
    def clear_order():
        print("Clearing order...")
        order_model.clear_items()
        order_model.set_note("")
        print(f"Total after clear: {order_model.get_total_price()}")
        print(f"Label background: {order_view.total_label.cget('bg')}")
        print(f"Expected background: {order_view.total_label_original_bg}")
    
    def check_color():
        current_bg = order_view.total_label.cget('bg')
        expected_bg = order_view.total_label_original_bg
        print(f"Current background: {current_bg}")
        print(f"Expected background: {expected_bg}")
        print(f"Colors match: {current_bg == expected_bg}")
    
    tk.Button(button_frame, text="Add Item", command=add_item, 
              bg=COLORS['primary'], fg='white').pack(side=tk.LEFT, padx=5)
    tk.Button(button_frame, text="Clear Order", command=clear_order,
              bg=COLORS['danger'], fg='white').pack(side=tk.LEFT, padx=5)
    tk.Button(button_frame, text="Check Color", command=check_color,
              bg=COLORS['secondary'], fg='white').pack(side=tk.LEFT, padx=5)
    tk.Button(button_frame, text="Quit", command=root.quit,
              bg=COLORS['text_muted'], fg='white').pack(side=tk.LEFT, padx=5)
    
    print("Test window opened.")
    print("1. Click 'Add Item' to add an item (should flash green)")
    print("2. Click 'Clear Order' to clear (should return to white)")
    print("3. Click 'Check Color' to verify background color")
    
    root.mainloop()

if __name__ == "__main__":
    test_total_color()