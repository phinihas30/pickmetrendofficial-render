#!/usr/bin/env python
"""
Debug script to test cart API responses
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
from django.test import RequestFactory
from django.contrib.auth.models import User
from rest_framework.test import force_authenticate
from orders.views import CartViewSet
from orders.models import Cart, CartItem
from products.models import Product, ProductVariant

def test_cart_api_responses():
    """Test cart API responses with variants"""
    print("🧪 TESTING CART API RESPONSES")
    print("=" * 60)
    
    # Create test user
    user, created = User.objects.get_or_create(
        username='api_test_user',
        defaults={'email': 'apitest@example.com'}
    )
    
    # Clear existing cart
    Cart.objects.filter(user=user).delete()
    
    # Get a product with variants
    product = Product.objects.filter(variants__isnull=False).first()
    if not product:
        print("❌ No products with variants found")
        return False
    
    variant = product.variants.first()
    if not variant:
        print("❌ No variants found for product")
        return False
    
    print(f"📦 Using product: {product.name}")
    print(f"🎨 Using variant: {variant.title} (ID: {variant.variant_id})")
    print(f"💰 Variant price: ₹{variant.price}")
    
    # Create request factory
    factory = RequestFactory()
    
    # Test 1: Add item to cart via API
    print(f"\n🔄 TEST 1: Adding item to cart via API")
    
    add_data = {
        'product_id': str(product.id),
        'quantity': 2,
        'variant_id': variant.variant_id
    }
    
    request = factory.post('/api/cart/add/', data=json.dumps(add_data), content_type='application/json')
    force_authenticate(request, user=user)
    
    view = CartViewSet()
    view.action = 'add_item'
    view.request = request
    view.format_kwarg = None
    
    try:
        response = view.add_item(request)
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 201:
            response_data = response.data
            print(f"   ✅ Item added successfully")
            print(f"   Response keys: {list(response_data.keys())}")
            
            if 'variant_id' in response_data:
                print(f"   Variant ID: {response_data['variant_id']}")
            if 'variant_details' in response_data:
                print(f"   Variant Details: {response_data['variant_details']}")
            if 'variant_price' in response_data:
                print(f"   Variant Price: ₹{response_data['variant_price']}")
            if 'total_price' in response_data:
                print(f"   Total Price: ₹{response_data['total_price']}")
        else:
            print(f"   ❌ Failed to add item: {response.data}")
            
    except Exception as e:
        print(f"   ❌ Error adding item: {str(e)}")
        import traceback
        traceback.print_exc()
    
    # Test 2: Get cart via API
    print(f"\n🔄 TEST 2: Getting cart via API")
    
    request = factory.get('/api/cart/')
    force_authenticate(request, user=user)
    
    view = CartViewSet()
    view.action = 'list'
    view.request = request
    view.format_kwarg = None
    
    try:
        response = view.list(request)
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            cart_data = response.data
            print(f"   ✅ Cart retrieved successfully")
            print(f"   Cart ID: {cart_data.get('id')}")
            print(f"   Total Items: {cart_data.get('total_items')}")
            print(f"   Total Price: ₹{cart_data.get('total_price')}")
            
            items = cart_data.get('items', [])
            print(f"   Items count: {len(items)}")
            
            for i, item in enumerate(items, 1):
                print(f"\n   Item {i}:")
                print(f"      Product: {item.get('product', {}).get('name')}")
                print(f"      Quantity: {item.get('quantity')}")
                print(f"      Variant ID: {item.get('variant_id', 'None')}")
                print(f"      Variant Details: {item.get('variant_details', 'None')}")
                print(f"      Variant Price: ₹{item.get('variant_price', 'None')}")
                print(f"      Total Price: ₹{item.get('total_price')}")
                
                # Verify the data
                if item.get('variant_id') == variant.variant_id:
                    print(f"      ✅ Variant ID matches")
                else:
                    print(f"      ❌ Variant ID mismatch: expected {variant.variant_id}, got {item.get('variant_id')}")
                
                expected_total = float(variant.price) * item.get('quantity', 0)
                actual_total = float(item.get('total_price', 0))
                if abs(expected_total - actual_total) < 0.01:
                    print(f"      ✅ Total price correct")
                else:
                    print(f"      ❌ Total price incorrect: expected ₹{expected_total}, got ₹{actual_total}")
        else:
            print(f"   ❌ Failed to get cart: {response.data}")
            
    except Exception as e:
        print(f"   ❌ Error getting cart: {str(e)}")
        import traceback
        traceback.print_exc()
    
    # Test 3: Add different variant of same product
    print(f"\n🔄 TEST 3: Adding different variant of same product")
    
    other_variants = product.variants.exclude(id=variant.id)
    if other_variants.exists():
        other_variant = other_variants.first()
        print(f"   Adding variant: {other_variant.title} (ID: {other_variant.variant_id})")
        
        add_data = {
            'product_id': str(product.id),
            'quantity': 1,
            'variant_id': other_variant.variant_id
        }
        
        request = factory.post('/api/cart/add/', data=json.dumps(add_data), content_type='application/json')
        force_authenticate(request, user=user)
        
        view = CartViewSet()
        view.action = 'add_item'
        view.request = request
        view.format_kwarg = None
        
        try:
            response = view.add_item(request)
            print(f"   Status: {response.status_code}")
            
            if response.status_code == 201:
                print(f"   ✅ Different variant added successfully")
                
                # Get updated cart
                request = factory.get('/api/cart/')
                force_authenticate(request, user=user)
                
                view = CartViewSet()
                view.action = 'list'
                view.request = request
                view.format_kwarg = None
                
                response = view.list(request)
                if response.status_code == 200:
                    cart_data = response.data
                    items = cart_data.get('items', [])
                    print(f"   Updated cart has {len(items)} items")
                    
                    # Should have 2 separate items for different variants
                    variant_ids = [item.get('variant_id') for item in items]
                    if len(set(variant_ids)) == len(items):
                        print(f"   ✅ Different variants stored as separate items")
                    else:
                        print(f"   ❌ Variants not properly separated")
                        
            else:
                print(f"   ❌ Failed to add different variant: {response.data}")
                
        except Exception as e:
            print(f"   ❌ Error adding different variant: {str(e)}")
    else:
        print(f"   ⚠️ No other variants available for testing")
    
    # Cleanup
    print(f"\n🧹 Cleaning up test data...")
    Cart.objects.filter(user=user).delete()
    user.delete()
    
    return True

def main():
    """Main function"""
    print("🚀 CART API DEBUG TEST")
    print("=" * 60)
    
    try:
        success = test_cart_api_responses()
        
        if success:
            print(f"\n🎉 API TESTS COMPLETED")
            print("Check the output above for any issues")
        else:
            print(f"\n❌ API TESTS FAILED")
            
    except Exception as e:
        print(f"\n💥 UNEXPECTED ERROR: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()
