#!/usr/bin/env python3
# Quick test for price calculation fix

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_price_calculation():
    """Test price calculation without GUI"""
    from optimized_client_app.models import OrderModel, ProductCatalog
    
    print("🧪 Testing price calculation...")
    
    # Create instances
    catalog = ProductCatalog()
    order = OrderModel()
    
    # Test prices
    print(f"📋 Available prices: {len(catalog.prices)} items")
    for item, price in list(catalog.prices.items())[:5]:
        print(f"  - {item}: {price} ₺")
    
    # Test adding items
    print("\n➕ Adding items to order...")
    
    # Add tea
    tea_price = catalog.get_price("Çay")
    print(f"🍵 Tea price: {tea_price} ₺")
    if tea_price:
        order.add_item("Çay", tea_price)
        print(f"✅ Added tea, total: {order.get_total_price()} ₺")
    
    # Add coffee
    coffee_price = catalog.get_price("Kahve (sade)")
    print(f"☕ Coffee price: {coffee_price} ₺")
    if coffee_price:
        order.add_item("Kahve (sade)", coffee_price)
        print(f"✅ Added coffee, total: {order.get_total_price()} ₺")
    
    # Final check
    print(f"\n🏁 Final total: {order.get_total_price()} ₺")
    print(f"📦 Items in order: {len(order.get_items())}")
    
    return order.get_total_price() > 0

if __name__ == "__main__":
    success = test_price_calculation()
    if success:
        print("✅ Price calculation test PASSED")
    else:
        print("❌ Price calculation test FAILED")