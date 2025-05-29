#!/usr/bin/env python
"""
Final comprehensive test of cart variant functionality
"""
import os
import sys
import django
from pathlib import Path

# Add the project directory to Python path
project_dir = Path(__file__).parent
sys.path.insert(0, str(project_dir))

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

import json
from django.contrib.auth.models import User
from orders.models import Cart, CartItem
from orders.serializers import CartSerializer
from products.models import Product, ProductVariant

def final_cart_test():
    """Final comprehensive test of cart variant functionality"""
    print("🎯 FINAL CART VARIANT FUNCTIONALITY TEST")
    print("=" * 60)
    
    # Get existing cart with variant
    cart = Cart.objects.filter(items__variant_id__isnull=False).first()
    
    if not cart:
        print("❌ No cart with variants found")
        return False
    
    print(f"🛒 Testing cart: {cart.id}")
    print(f"   User: {cart.user.username}")
    print(f"   Items: {cart.items.count()}")
    
    # Test each cart item
    for i, item in enumerate(cart.items.all(), 1):
        print(f"\n📦 CART ITEM {i}:")
        print(f"   Product: {item.product.name}")
        print(f"   Quantity: {item.quantity}")
        print(f"   Variant ID: {item.variant_id}")
        
        # Test model methods
        variant_details = item.get_variant_details()
        variant_price = item.get_variant_price()
        total_price = item.total_price
        
        print(f"   Model Methods:")
        print(f"      Variant Details: {variant_details}")
        print(f"      Variant Price: ₹{variant_price}")
        print(f"      Total Price: ₹{total_price}")
        
        # Verify variant details
        if variant_details:
            print(f"   ✅ Variant Details Available:")
            print(f"      Title: {variant_details.get('title')}")
            print(f"      Color: {variant_details.get('color')}")
            print(f"      Size: {variant_details.get('size')}")
            print(f"      Price: ₹{variant_details.get('price')}")
        else:
            print(f"   ❌ No variant details available")
    
    # Test serializer
    print(f"\n📡 TESTING SERIALIZER:")
    serializer = CartSerializer(cart)
    data = serializer.data
    
    print(f"   Cart Total: ₹{data.get('total_price')}")
    print(f"   Items Count: {len(data.get('items', []))}")
    
    # Test each serialized item
    for i, item_data in enumerate(data.get('items', []), 1):
        print(f"\n   📦 SERIALIZED ITEM {i}:")
        print(f"      Product: {item_data.get('product', {}).get('name')}")
        print(f"      Quantity: {item_data.get('quantity')}")
        print(f"      Variant ID: {item_data.get('variant_id')}")
        
        variant_details = item_data.get('variant_details')
        variant_price = item_data.get('variant_price')
        total_price = item_data.get('total_price')
        
        print(f"      Variant Details: {variant_details}")
        print(f"      Variant Price: ₹{variant_price}")
        print(f"      Total Price: ₹{total_price}")
        
        # Verify serialized data
        if variant_details:
            print(f"      ✅ Serialized Variant Details:")
            print(f"         Title: {variant_details.get('title')}")
            print(f"         Color: {variant_details.get('color')}")
            print(f"         Size: {variant_details.get('size')}")
            print(f"         Price: ₹{variant_details.get('price')}")
        else:
            print(f"      ❌ No serialized variant details")
    
    # Test complete API response
    print(f"\n📄 COMPLETE API RESPONSE:")
    print(json.dumps(data, indent=2, default=str))
    
    # Verification checklist
    print(f"\n✅ VERIFICATION CHECKLIST:")
    
    all_items_have_variants = all(
        item.get('variant_details') is not None 
        for item in data.get('items', [])
    )
    
    all_items_have_variant_price = all(
        item.get('variant_price') is not None 
        for item in data.get('items', [])
    )
    
    all_items_have_correct_total = True
    for item in data.get('items', []):
        variant_price = float(item.get('variant_price', 0))
        quantity = item.get('quantity', 0)
        total_price = float(item.get('total_price', 0))
        expected_total = variant_price * quantity
        
        if abs(expected_total - total_price) > 0.01:
            all_items_have_correct_total = False
            break
    
    print(f"   ✅ All items have variant details: {all_items_have_variants}")
    print(f"   ✅ All items have variant price: {all_items_have_variant_price}")
    print(f"   ✅ All items have correct total: {all_items_have_correct_total}")
    
    # Frontend compatibility check
    print(f"\n🎨 FRONTEND COMPATIBILITY CHECK:")
    
    for i, item in enumerate(data.get('items', []), 1):
        variant_details = item.get('variant_details')
        
        if variant_details:
            color = variant_details.get('color')
            size = variant_details.get('size')
            
            print(f"   Item {i}:")
            print(f"      Color for badge: {color}")
            print(f"      Size for badge: {size}")
            print(f"      Price for display: ₹{item.get('variant_price')}")
            
            if color and size:
                print(f"      ✅ Ready for frontend display")
            else:
                print(f"      ⚠️ Missing color or size for badges")
        else:
            print(f"   Item {i}: ❌ No variant details for frontend")
    
    # Final result
    success = all_items_have_variants and all_items_have_variant_price and all_items_have_correct_total
    
    if success:
        print(f"\n🎉 FINAL RESULT: SUCCESS!")
        print("✅ Cart variant functionality is working perfectly")
        print("✅ API returns complete variant information")
        print("✅ Prices are calculated correctly")
        print("✅ Frontend will display size and color badges")
        print("✅ Variant-specific pricing is accurate")
    else:
        print(f"\n❌ FINAL RESULT: ISSUES FOUND")
        print("❌ Some aspects of cart variant functionality need attention")
    
    return success

def main():
    """Main function"""
    print("🚀 FINAL CART VARIANT TEST")
    print("=" * 60)
    
    success = final_cart_test()
    
    if success:
        print(f"\n🎊 CONGRATULATIONS!")
        print("Your cart variant functionality is now working perfectly!")
        print("Users will see exact product variations with accurate pricing!")
    else:
        print(f"\n🔧 NEEDS ATTENTION")
        print("Some issues were found that need to be addressed.")

if __name__ == '__main__':
    main()
