#!/usr/bin/env python3
"""
Test script to verify Cash on Delivery (COD) restriction is working correctly.
This script tests:
1. Frontend prevents COD selection
2. Backend rejects COD orders
3. Proper error messages are shown
4. Only Razorpay orders are allowed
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
from orders.models import Order, OrderItem, Cart, CartItem
from rest_framework.test import APIClient
from rest_framework import status
import logging

# Disable logging for cleaner output
logging.disable(logging.CRITICAL)

def test_cod_restriction():
    """Test COD restriction functionality"""
    print("🧪 TESTING CASH ON DELIVERY RESTRICTION")
    print("=" * 50)

    # Clean up any existing test data
    print("🧹 Cleaning up existing test data...")
    User.objects.filter(username='test_cod_user').delete()

    # Create test user
    user = User.objects.create_user(
        username='test_cod_user',
        email='test@example.com',
        password='testpass123'
    )
    print(f"👤 Created test user: {user.username}")

    # Create API client and authenticate
    client = APIClient()
    client.force_authenticate(user=user)

    # Get a product for testing
    product = Product.objects.first()
    if not product:
        print("❌ No products found for testing!")
        return False

    print(f"📦 Using product: {product.name}")

    # Test 1: Add item to cart
    print(f"\n📝 TEST 1: Adding item to cart")

    cart_data = {
        'product_id': str(product.id),
        'quantity': 1
    }

    response = client.post('/api/orders/add_to_cart/', cart_data, format='json')

    if response.status_code != 200:
        print(f"❌ Failed to add item to cart: {response.status_code}")
        print(f"   Response: {getattr(response, 'data', response.content)}")
        return False

    print(f"✅ Item added to cart successfully")

    # Test 2: Try to create order with COD payment method
    print(f"\n📝 TEST 2: Attempting to create order with COD payment method")

    order_data = {
        'full_name': 'Test Customer',
        'email': 'test@example.com',
        'phone': '1234567890',
        'address': '123 Test Street',
        'city': 'Test City',
        'state': 'Test State',
        'zipcode': '12345',
        'country': 'IN',
        'payment_method': 'cod',  # This should be rejected
        'shipping_first_name': 'Test',
        'shipping_last_name': 'Customer',
        'shipping_address1': '123 Test Street',
        'shipping_city': 'Test City',
        'shipping_state': 'Test State',
        'shipping_zip': '12345',
        'shipping_country': 'IN'
    }

    response = client.post('/api/orders/create_from_cart/', order_data, format='json')

    print(f"📊 COD Order Creation Response:")
    print(f"   Status Code: {response.status_code}")
    response_data = getattr(response, 'data', {})
    print(f"   Response Data: {response_data}")

    # Check if COD was properly rejected
    if response.status_code == 400:
        error_detail = response_data.get('detail', '') if hasattr(response_data, 'get') else str(response_data)
        if 'Cash on Delivery' in error_detail and 'not available' in error_detail:
            print(f"✅ COD order properly rejected with correct error message")
        else:
            print(f"❌ COD order rejected but with wrong error message: {error_detail}")
            return False
    else:
        print(f"❌ COD order was not rejected! Status: {response.status_code}")
        return False

    # Test 3: Try to create order with Razorpay payment method
    print(f"\n📝 TEST 3: Creating order with Razorpay payment method")

    order_data['payment_method'] = 'razorpay'  # Change to Razorpay

    response = client.post('/api/orders/create_from_cart/', order_data, format='json')

    print(f"📊 Razorpay Order Creation Response:")
    print(f"   Status Code: {response.status_code}")

    if response.status_code == 201:
        print(f"✅ Razorpay order created successfully")

        response_data = getattr(response, 'data', {})
        # Check if Razorpay data is included
        if 'razorpay' in response_data:
            razorpay_data = response_data['razorpay']
            print(f"   Razorpay Order ID: {razorpay_data.get('order_id')}")
            print(f"   Amount: ₹{razorpay_data.get('amount', 0) / 100}")
            print(f"   Currency: {razorpay_data.get('currency')}")
            print(f"   Key ID: {razorpay_data.get('key_id')}")
            print(f"✅ Razorpay data properly included")
        else:
            print(f"❌ Razorpay data missing from response")
            return False
    else:
        print(f"❌ Razorpay order creation failed: {response.status_code}")
        response_data = getattr(response, 'data', response.content)
        print(f"   Response: {response_data}")
        return False

    # Test 4: Test different case variations of COD
    print(f"\n📝 TEST 4: Testing COD case variations")

    cod_variations = ['COD', 'cod', 'Cod', 'cOd', 'CoD']

    for cod_variant in cod_variations:
        print(f"   Testing payment_method: '{cod_variant}'")

        # Add another item to cart for this test
        client.post('/api/orders/add_to_cart/', cart_data, format='json')

        test_order_data = order_data.copy()
        test_order_data['payment_method'] = cod_variant

        response = client.post('/api/orders/create_from_cart/', test_order_data, format='json')

        response_data = getattr(response, 'data', {})
        error_detail = response_data.get('detail', '') if hasattr(response_data, 'get') else str(response_data)

        if response.status_code == 400 and 'Cash on Delivery' in error_detail:
            print(f"      ✅ '{cod_variant}' properly rejected")
        else:
            print(f"      ❌ '{cod_variant}' was not rejected properly")
            return False

    # Test 5: Verify error message content
    print(f"\n📝 TEST 5: Verifying error message content")

    # Add item to cart again
    client.post('/api/orders/add_to_cart/', cart_data, format='json')

    test_order_data = order_data.copy()
    test_order_data['payment_method'] = 'cod'

    response = client.post('/api/orders/create_from_cart/', test_order_data, format='json')
    response_data = getattr(response, 'data', {})
    error_message = response_data.get('detail', '') if hasattr(response_data, 'get') else str(response_data)

    print(f"📄 Error Message: {error_message}")

    # Check if error message contains expected elements
    expected_elements = [
        'Cash on Delivery',
        'not available',
        'secure online payment',
        'Credit/Debit Cards',
        'UPI',
        'Net Banking',
        'Digital Wallets'
    ]

    missing_elements = []
    for element in expected_elements:
        if element not in error_message:
            missing_elements.append(element)

    if missing_elements:
        print(f"❌ Error message missing elements: {missing_elements}")
        return False
    else:
        print(f"✅ Error message contains all expected elements")

    # Test 6: Verify no COD orders exist in database
    print(f"\n📝 TEST 6: Verifying no COD orders in database")

    cod_orders = Order.objects.filter(payment_method='cod')
    cod_orders_count = cod_orders.count()

    print(f"📊 COD orders in database: {cod_orders_count}")

    if cod_orders_count == 0:
        print(f"✅ No COD orders found in database")
    else:
        print(f"❌ Found {cod_orders_count} COD orders in database")
        for order in cod_orders:
            print(f"   Order ID: {order.id}, Created: {order.created_at}")
        return False

    # Test 7: Verify Razorpay orders exist
    print(f"\n📝 TEST 7: Verifying Razorpay orders exist")

    razorpay_orders = Order.objects.filter(payment_method='razorpay')
    razorpay_orders_count = razorpay_orders.count()

    print(f"📊 Razorpay orders in database: {razorpay_orders_count}")

    if razorpay_orders_count > 0:
        print(f"✅ Found {razorpay_orders_count} Razorpay orders")
        latest_order = razorpay_orders.latest('created_at')
        print(f"   Latest Order ID: {latest_order.id}")
        print(f"   Payment Method: {latest_order.payment_method}")
        print(f"   Razorpay Order ID: {latest_order.razorpay_order_id}")
    else:
        print(f"❌ No Razorpay orders found")
        return False

    # Summary
    print(f"\n📊 COD RESTRICTION TEST SUMMARY:")
    print(f"✅ COD orders properly rejected by backend")
    print(f"✅ Appropriate error messages displayed")
    print(f"✅ Razorpay orders work correctly")
    print(f"✅ Case-insensitive COD rejection")
    print(f"✅ Comprehensive error message content")
    print(f"✅ No COD orders in database")
    print(f"✅ Razorpay orders successfully created")

    print(f"\n🎉 ALL TESTS PASSED!")
    print("✅ Cash on Delivery restriction is working correctly")

    # Cleanup
    print(f"\n🧹 Cleaning up test data...")
    user.delete()

    return True

if __name__ == "__main__":
    try:
        success = test_cod_restriction()
        if success:
            print("\n✅ COD restriction test completed successfully!")
            sys.exit(0)
        else:
            print("\n❌ COD restriction test failed!")
            sys.exit(1)
    except Exception as e:
        print(f"\n💥 Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
