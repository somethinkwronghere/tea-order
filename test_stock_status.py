#!/usr/bin/env python3
"""
Test stock status functionality
"""

from optimized_client_app.models import ProductCatalog

def test_stock_status():
    """Test stock status functionality"""
    print("=== Testing Stock Status ===")
    
    # Create product catalog
    catalog = ProductCatalog()
    
    # Show initial stock
    print("\n1. Initial stock status:")
    items = ["Çay", "Büyük Çay", "Kahve (sade)", "Madensuyu"]
    for item in items:
        in_stock = catalog.is_in_stock(item)
        print(f"  {item}: {'✅ In Stock' if in_stock else '❌ Out of Stock'}")
    
    # Update some items to out of stock
    print("\n2. Setting some items out of stock...")
    stock_update = {
        "Çay": False,
        "Kahve (sade)": False,
        "Madensuyu": True
    }
    catalog.update_stock(stock_update)
    
    # Show updated stock
    print("\n3. Updated stock status:")
    for item in items:
        in_stock = catalog.is_in_stock(item)
        print(f"  {item}: {'✅ In Stock' if in_stock else '❌ Out of Stock'}")
    
    # Test prices
    print("\n4. Prices:")
    for item in items:
        price = catalog.get_price(item)
        print(f"  {item}: {price} ₺")

if __name__ == "__main__":
    test_stock_status()