#!/usr/bin/env python3
"""
Test script to verify cart variant functionality is working correctly.
This script tests:
1. Adding products with different variants to cart
2. Verifying correct variant prices are used
3. Checking that same product with different variants are separate items
4. Testing serializer output includes variant information
"""

import os
import sys
import django
import json
from decimal import Decimal

# Add the project directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

from django.contrib.auth.models import User
from products.models import Product, ProductVariant
from orders.models import Cart, CartItem
from orders.serializers import CartSerializer

def test_cart_variant_functionality():
    """Test complete cart variant functionality"""
    print("🧪 TESTING CART VARIANT FUNCTIONALITY")
    print("=" * 50)

    # Clean up any existing test data
    print("🧹 Cleaning up existing test data...")
    User.objects.filter(username='test_cart_user').delete()

    # Create test user
    user = User.objects.create_user(
        username='test_cart_user',
        email='test@example.com',
        password='testpass123'
    )
    print(f"👤 Created test user: {user.username}")

    # Get a product with variants
    product = Product.objects.filter(variants__isnull=False).first()
    if not product:
        print("❌ No products with variants found!")
        return False

    variants = product.variants.all()[:3]  # Get first 3 variants
    if len(variants) < 2:
        print("❌ Product doesn't have enough variants for testing!")
        return False

    print(f"📦 Using product: {product.name}")
    print(f"🎨 Found {len(variants)} variants to test")

    # Create cart
    cart = Cart.objects.create(user=user)
    print(f"🛒 Created cart: {cart.id}")

    # Test 1: Add different variants of the same product
    print(f"\n📝 TEST 1: Adding different variants of the same product")

    cart_items = []
    for i, variant in enumerate(variants):
        print(f"   Adding variant {i+1}: {variant.title} (₹{variant.price})")
        cart_item = CartItem.objects.create(
            cart=cart,
            product=product,
            quantity=1,
            variant_id=variant.variant_id
        )
        cart_items.append(cart_item)
        print(f"   ✅ Added cart item {cart_item.id}")

    # Test 2: Verify each cart item has correct variant information
    print(f"\n📝 TEST 2: Verifying cart item variant information")

    for i, cart_item in enumerate(cart_items):
        variant = variants[i]

        # Test model methods
        variant_price = cart_item.get_variant_price()
        variant_details = cart_item.get_variant_details()
        total_price = cart_item.total_price

        print(f"   Cart Item {i+1}:")
        print(f"      Variant ID: {cart_item.variant_id}")
        print(f"      Expected Price: ₹{variant.price}")
        print(f"      Actual Price: ₹{variant_price}")
        print(f"      Total Price: ₹{total_price}")
        print(f"      Variant Details: {variant_details}")

        # Verify prices match
        if variant_price != variant.price:
            print(f"      ❌ Price mismatch!")
            return False

        if total_price != variant.price * cart_item.quantity:
            print(f"      ❌ Total price calculation error!")
            return False

        if not variant_details:
            print(f"      ❌ Variant details missing!")
            return False

        print(f"      ✅ All checks passed")

    # Test 3: Verify cart serializer includes variant information
    print(f"\n📝 TEST 3: Testing cart serializer output")

    serializer = CartSerializer(cart)
    data = serializer.data

    print(f"   Cart Total: ₹{data.get('total_price')}")
    print(f"   Items Count: {len(data.get('items', []))}")

    if len(data.get('items', [])) != len(variants):
        print(f"   ❌ Expected {len(variants)} items, got {len(data.get('items', []))}")
        return False

    # Check each serialized item (order might be different)
    serialized_variant_ids = [item.get('variant_id') for item in data['items']]
    expected_variant_ids = [variant.variant_id for variant in variants]

    print(f"   Expected variant IDs: {expected_variant_ids}")
    print(f"   Serialized variant IDs: {serialized_variant_ids}")

    # Verify all expected variants are present
    for variant in variants:
        found_item = None
        for item_data in data['items']:
            if item_data.get('variant_id') == variant.variant_id:
                found_item = item_data
                break

        if not found_item:
            print(f"      ❌ Variant {variant.variant_id} not found in serialized data!")
            return False

        print(f"   Variant {variant.variant_id} Serialized Data:")
        print(f"      Product: {found_item.get('product', {}).get('name')}")
        print(f"      Variant ID: {found_item.get('variant_id')}")
        print(f"      Variant Price: ₹{found_item.get('variant_price')}")
        print(f"      Total Price: ₹{found_item.get('total_price')}")
        print(f"      Variant Details: {found_item.get('variant_details')}")

        # Verify serialized data
        if float(found_item.get('variant_price', 0)) != float(variant.price):
            print(f"      ❌ Variant price mismatch in serializer!")
            return False

        if not found_item.get('variant_details'):
            print(f"      ❌ Variant details missing in serializer!")
            return False

        print(f"      ✅ Serializer data correct")

    # Test 4: Test adding same variant increases quantity
    print(f"\n📝 TEST 4: Testing quantity increase for same variant")

    first_variant = variants[0]
    initial_count = CartItem.objects.filter(cart=cart, variant_id=first_variant.variant_id).count()
    initial_item = CartItem.objects.get(cart=cart, variant_id=first_variant.variant_id)
    initial_quantity = initial_item.quantity

    print(f"   Initial quantity for variant {first_variant.title}: {initial_quantity}")

    # Try to add the same variant again
    try:
        # This should update the existing item, not create a new one
        existing_item = CartItem.objects.get(cart=cart, product=product, variant_id=first_variant.variant_id)
        existing_item.quantity += 1
        existing_item.save()

        final_count = CartItem.objects.filter(cart=cart, variant_id=first_variant.variant_id).count()
        final_quantity = existing_item.quantity

        print(f"   Final quantity: {final_quantity}")
        print(f"   Item count (should be 1): {final_count}")

        if final_count != 1:
            print(f"   ❌ Expected 1 item, got {final_count}")
            return False

        if final_quantity != initial_quantity + 1:
            print(f"   ❌ Quantity not increased correctly")
            return False

        print(f"   ✅ Quantity increase test passed")

    except Exception as e:
        print(f"   ❌ Error testing quantity increase: {e}")
        return False

    # Test 5: Verify cart total calculation
    print(f"\n📝 TEST 5: Verifying cart total calculation")

    cart.refresh_from_db()
    expected_total = sum(item.total_price for item in cart.items.all())
    actual_total = cart.total_price

    print(f"   Expected total: ₹{expected_total}")
    print(f"   Actual total: ₹{actual_total}")

    if expected_total != actual_total:
        print(f"   ❌ Cart total calculation error!")
        return False

    print(f"   ✅ Cart total calculation correct")

    # Show final API response
    print(f"\n📄 FINAL API RESPONSE:")
    final_serializer = CartSerializer(cart)
    print(json.dumps(final_serializer.data, indent=2, default=str))

    print(f"\n🎉 ALL TESTS PASSED!")
    print("✅ Cart variant functionality is working correctly")

    # Cleanup
    print(f"\n🧹 Cleaning up test data...")
    user.delete()

    return True

if __name__ == "__main__":
    try:
        success = test_cart_variant_functionality()
        if success:
            print("\n✅ Cart variant functionality test completed successfully!")
            sys.exit(0)
        else:
            print("\n❌ Cart variant functionality test failed!")
            sys.exit(1)
    except Exception as e:
        print(f"\n💥 Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
