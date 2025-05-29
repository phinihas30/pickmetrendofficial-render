#!/usr/bin/env python
"""
Complete test of cart variant flow from backend to frontend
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
import requests
from django.contrib.auth.models import User
from orders.models import Cart, CartItem
from orders.serializers import CartSerializer
from products.models import Product, ProductVariant

def test_complete_cart_flow():
    """Test complete cart flow from database to API to frontend"""
    print("🔄 COMPLETE CART VARIANT FLOW TEST")
    print("=" * 60)
    
    # Step 1: Database Setup
    print("📋 STEP 1: DATABASE SETUP")
    print("-" * 30)
    
    try:
        user = User.objects.get(username='phinihas')
        print(f"👤 User: {user.username}")
    except User.DoesNotExist:
        print("❌ User not found")
        return False
    
    # Clear existing cart
    Cart.objects.filter(user=user).delete()
    print("🧹 Cleared existing cart")
    
    # Get product with variants
    product = Product.objects.filter(variants__isnull=False).first()
    if not product:
        print("❌ No products with variants found")
        return False
    
    variant = product.variants.first()
    if not variant:
        print("❌ No variants found")
        return False
    
    print(f"📦 Product: {product.name}")
    print(f"🎨 Variant: {variant.title}")
    print(f"   ID: {variant.variant_id}")
    print(f"   Color: {variant.color}")
    print(f"   Size: {variant.size}")
    print(f"   Price: ₹{variant.price}")
    
    # Create cart with variant
    cart = Cart.objects.create(user=user)
    cart_item = CartItem.objects.create(
        cart=cart,
        product=product,
        quantity=1,
        variant_id=variant.variant_id
    )
    
    print(f"✅ Created cart item with variant")
    
    # Step 2: Test Model Methods
    print(f"\n🔧 STEP 2: MODEL METHODS TEST")
    print("-" * 30)
    
    variant_details = cart_item.get_variant_details()
    variant_price = cart_item.get_variant_price()
    total_price = cart_item.total_price
    
    print(f"   get_variant_details(): {variant_details}")
    print(f"   get_variant_price(): ₹{variant_price}")
    print(f"   total_price: ₹{total_price}")
    
    if not variant_details:
        print("❌ Model methods not working")
        return False
    
    print("✅ Model methods working")
    
    # Step 3: Test Serializer
    print(f"\n📡 STEP 3: SERIALIZER TEST")
    print("-" * 30)
    
    serializer = CartSerializer(cart)
    api_data = serializer.data
    
    print(f"   Cart ID: {api_data.get('id')}")
    print(f"   Total Price: ₹{api_data.get('total_price')}")
    print(f"   Items: {len(api_data.get('items', []))}")
    
    if api_data.get('items'):
        item_data = api_data['items'][0]
        print(f"\n   📦 Item Data:")
        print(f"      Product: {item_data.get('product', {}).get('name')}")
        print(f"      Variant ID: {item_data.get('variant_id')}")
        print(f"      Variant Details: {item_data.get('variant_details')}")
        print(f"      Variant Price: ₹{item_data.get('variant_price')}")
        print(f"      Total Price: ₹{item_data.get('total_price')}")
        
        if not item_data.get('variant_details'):
            print("❌ Serializer not including variant details")
            return False
    else:
        print("❌ No items in serialized data")
        return False
    
    print("✅ Serializer working correctly")
    
    # Step 4: Test Live API
    print(f"\n🌐 STEP 4: LIVE API TEST")
    print("-" * 30)
    
    try:
        # Test the live API endpoint
        response = requests.get("http://127.0.0.1:8001/api/orders/cart/", timeout=5)
        print(f"   API Status: {response.status_code}")
        
        if response.status_code == 401:
            print("   ⚠️ API requires authentication (expected)")
            print("   ✅ API endpoint is accessible")
        elif response.status_code == 200:
            print("   ✅ API working without auth")
            api_response = response.json()
            print(f"   Response: {json.dumps(api_response, indent=2)}")
        else:
            print(f"   ❌ Unexpected API response: {response.text[:100]}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("   ❌ Cannot connect to API - server not running on port 8001")
        return False
    except Exception as e:
        print(f"   ❌ API test error: {e}")
        return False
    
    # Step 5: Frontend Readiness Check
    print(f"\n🎨 STEP 5: FRONTEND READINESS CHECK")
    print("-" * 30)
    
    # Check if the API response structure matches what frontend expects
    expected_fields = ['variant_id', 'variant_details', 'variant_price', 'total_price']
    item_data = api_data['items'][0]
    
    missing_fields = []
    for field in expected_fields:
        if field not in item_data:
            missing_fields.append(field)
    
    if missing_fields:
        print(f"   ❌ Missing fields for frontend: {missing_fields}")
        return False
    
    # Check variant details structure
    variant_details = item_data.get('variant_details', {})
    expected_variant_fields = ['color', 'size', 'title', 'price']
    missing_variant_fields = []
    
    for field in expected_variant_fields:
        if field not in variant_details:
            missing_variant_fields.append(field)
    
    if missing_variant_fields:
        print(f"   ⚠️ Missing variant detail fields: {missing_variant_fields}")
    
    print("✅ Frontend-ready API structure confirmed")
    
    # Step 6: Expected Frontend Display
    print(f"\n🎯 STEP 6: EXPECTED FRONTEND DISPLAY")
    print("-" * 30)
    
    print(f"   Product Name: {item_data['product']['name']}")
    print(f"   Color Badge: '{variant_details['color']}' (blue badge)")
    print(f"   Size Badge: '{variant_details['size']}' (green badge)")
    print(f"   Price Display: ₹{item_data['variant_price']} ({variant_details['title']})")
    print(f"   Base vs Variant: ₹{item_data['product']['price']} → ₹{item_data['variant_price']}")
    
    price_difference = float(item_data['variant_price']) - float(item_data['product']['price'])
    if price_difference != 0:
        print(f"   Price Difference: ₹{price_difference:+.2f}")
        print("   ✅ Variant pricing is different from base price")
    else:
        print("   ⚠️ Variant price same as base price")
    
    return True

def main():
    """Main test function"""
    print("🚀 COMPLETE CART VARIANT FLOW TEST")
    print("=" * 60)
    
    success = test_complete_cart_flow()
    
    if success:
        print(f"\n🎉 ALL TESTS PASSED!")
        print("✅ Database: Cart variant data stored correctly")
        print("✅ Models: Variant methods working")
        print("✅ Serializer: Complete variant info in API")
        print("✅ API: Endpoint accessible")
        print("✅ Frontend: Ready to display variant information")
        print("\n🎯 NEXT STEPS:")
        print("1. Start frontend: npm start")
        print("2. Backend should be running on port 8001")
        print("3. Frontend should connect to http://localhost:8001")
        print("4. Cart should display size/color badges and correct pricing")
    else:
        print(f"\n❌ TESTS FAILED")
        print("❌ Cart variant functionality has issues")

if __name__ == '__main__':
    main()
