#!/usr/bin/env python3
"""
Test script to verify order synchronization between Django backend and Printify.
This script tests:
1. Order creation in Django
2. Order placement on Printify
3. Synchronization between both systems
4. Printify order ID storage in Django
5. Order status tracking
"""

import os
import sys
import django
import json
from decimal import Decimal
from unittest.mock import patch, MagicMock

# Add the project directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

from django.contrib.auth.models import User
from products.models import Product, ProductVariant
from orders.models import Order, OrderItem, Cart, CartItem
from printify.models import PrintifyOrder
from utils.printify import place_printify_order
from orders.views_printify import handle_payment_success
from django.test import RequestFactory
import logging

# Disable logging for cleaner output
logging.disable(logging.CRITICAL)

def test_order_printify_synchronization():
    """Test complete order synchronization between Django and Printify"""
    print("🧪 TESTING ORDER-PRINTIFY SYNCHRONIZATION")
    print("=" * 60)
    
    # Clean up any existing test data
    print("🧹 Cleaning up existing test data...")
    User.objects.filter(username='test_order_user').delete()
    
    # Create test user
    user = User.objects.create_user(
        username='test_order_user',
        email='test@example.com',
        password='testpass123'
    )
    print(f"👤 Created test user: {user.username}")
    
    # Get a product with variants and Printify ID
    product = Product.objects.filter(
        variants__isnull=False,
        printify_id__isnull=False
    ).first()
    
    if not product:
        print("❌ No products with variants and Printify ID found!")
        return False
    
    if not hasattr(product, 'printify_id') or not product.printify_id:
        print("❌ Product doesn't have Printify ID!")
        return False
    
    variant = product.variants.first()
    if not variant:
        print("❌ Product doesn't have variants!")
        return False
    
    print(f"📦 Using product: {product.name}")
    print(f"🎨 Using variant: {variant.title}")
    print(f"🔗 Printify Product ID: {product.printify_id}")
    print(f"🔗 Variant ID: {variant.variant_id}")
    
    # Test 1: Create Django Order
    print(f"\n📝 TEST 1: Creating Django Order")
    
    order = Order.objects.create(
        user=user,
        full_name="Test Customer",
        email="test@example.com",
        phone="1234567890",
        address="123 Test Street",
        city="Test City",
        state="Test State",
        zipcode="12345",
        country="India",
        total=variant.price,
        payment_method="razorpay",
        shipping_first_name="Test",
        shipping_last_name="Customer",
        shipping_address1="123 Test Street",
        shipping_city="Test City",
        shipping_state="Test State",
        shipping_zip="12345",
        shipping_country="India"
    )
    
    order_item = OrderItem.objects.create(
        order=order,
        product=product,
        price=variant.price,
        quantity=1,
        variant_id=variant.variant_id
    )
    
    print(f"✅ Created Django order: {order.id}")
    print(f"✅ Created order item: {order_item.id}")
    print(f"   Product: {order_item.product.name}")
    print(f"   Variant ID: {order_item.variant_id}")
    print(f"   Quantity: {order_item.quantity}")
    print(f"   Price: ₹{order_item.price}")
    
    # Test 2: Mock Printify API and test order placement
    print(f"\n📝 TEST 2: Testing Printify Order Placement")
    
    # Mock the Printify API response
    mock_printify_response = {
        'id': 'printify_order_12345',
        'status': 'pending',
        'external_id': f"{order.id}-{order_item.id}",
        'line_items': [
            {
                'product_id': product.printify_id,
                'variant_id': variant.variant_id,
                'quantity': 1
            }
        ]
    }
    
    # Test the place_printify_order function with mock
    customer_details = {
        'first_name': order.shipping_first_name or order.full_name.split()[0],
        'last_name': order.shipping_last_name or order.full_name.split()[-1],
        'email': order.email,
        'phone': order.phone,
        'address1': order.shipping_address1 or order.address,
        'city': order.shipping_city or order.city,
        'state': order.shipping_state or order.state,
        'zip': order.shipping_zip or order.zipcode,
        'country': order.shipping_country or order.country
    }
    
    with patch('utils.printify.requests.post') as mock_post:
        # Mock successful Printify API response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_printify_response
        mock_post.return_value = mock_response
        
        # Test the place_printify_order function
        printify_result = place_printify_order(
            order_id=f"{order.id}-{order_item.id}",
            customer_details=customer_details,
            printify_product_id=product.printify_id,
            variant_id=variant.variant_id,
            quantity=1
        )
        
        print(f"📡 Printify API call result:")
        print(f"   Success: {printify_result.get('success')}")
        print(f"   Printify Order ID: {printify_result.get('printify_order_id')}")
        print(f"   Message: {printify_result.get('message', 'N/A')}")
        
        if not printify_result.get('success'):
            print(f"❌ Printify order placement failed!")
            return False
        
        print(f"✅ Printify order placement successful")
    
    # Test 3: Test payment success handler
    print(f"\n📝 TEST 3: Testing Payment Success Handler")
    
    # Mark order as unpaid first
    order.is_paid = False
    order.payment_status = 'pending'
    order.save()
    
    # Create a mock request for payment success
    factory = RequestFactory()
    request_data = {
        'order_id': str(order.id),
        'payment_id': 'razorpay_payment_12345',
        'signature': 'test_signature'
    }
    
    request = factory.post(
        '/api/orders/payment-success/',
        data=json.dumps(request_data),
        content_type='application/json'
    )
    
    with patch('utils.printify.requests.post') as mock_post:
        # Mock successful Printify API response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_printify_response
        mock_post.return_value = mock_response
        
        # Call the payment success handler
        response = handle_payment_success(request)
        response_data = json.loads(response.content)
        
        print(f"💳 Payment success handler result:")
        print(f"   Success: {response_data.get('success')}")
        print(f"   Order ID: {response_data.get('order_id')}")
        print(f"   All Printify orders successful: {response_data.get('all_printify_orders_successful')}")
        
        if not response_data.get('success'):
            print(f"❌ Payment success handler failed!")
            print(f"   Error: {response_data.get('error')}")
            return False
        
        print(f"✅ Payment success handler successful")
    
    # Test 4: Verify order synchronization
    print(f"\n📝 TEST 4: Verifying Order Synchronization")
    
    # Refresh order and order item from database
    order.refresh_from_db()
    order_item.refresh_from_db()
    
    print(f"🔍 Django Order Status:")
    print(f"   Order ID: {order.id}")
    print(f"   Payment Status: {order.payment_status}")
    print(f"   Is Paid: {order.is_paid}")
    print(f"   Status: {order.status}")
    
    print(f"🔍 Django Order Item Status:")
    print(f"   Order Item ID: {order_item.id}")
    print(f"   Product: {order_item.product.name}")
    print(f"   Variant ID: {order_item.variant_id}")
    print(f"   Printify Order ID: {order_item.printify_order_id}")
    
    # Check if Printify order ID was stored
    if not order_item.printify_order_id:
        print(f"❌ Printify order ID not stored in Django order item!")
        return False
    
    print(f"✅ Printify order ID properly stored: {order_item.printify_order_id}")
    
    # Test 5: Check Printify Order model (if exists)
    print(f"\n📝 TEST 5: Checking Printify Order Model")
    
    try:
        printify_orders = PrintifyOrder.objects.filter(external_id=f"{order.id}-{order_item.id}")
        if printify_orders.exists():
            printify_order = printify_orders.first()
            print(f"🔍 Printify Order Model:")
            print(f"   Printify ID: {printify_order.printify_id}")
            print(f"   External ID: {printify_order.external_id}")
            print(f"   Status: {printify_order.status}")
            print(f"   User: {printify_order.user}")
            print(f"✅ Printify order model exists")
        else:
            print(f"ℹ️  No Printify order model found (this is normal if not implemented)")
    except Exception as e:
        print(f"ℹ️  Printify order model check failed: {e}")
    
    # Test 6: Verify data consistency
    print(f"\n📝 TEST 6: Verifying Data Consistency")
    
    consistency_checks = []
    
    # Check if variant ID matches
    if order_item.variant_id == variant.variant_id:
        consistency_checks.append("✅ Variant ID consistency")
    else:
        consistency_checks.append("❌ Variant ID mismatch")
    
    # Check if product matches
    if order_item.product.id == product.id:
        consistency_checks.append("✅ Product consistency")
    else:
        consistency_checks.append("❌ Product mismatch")
    
    # Check if price matches variant price
    if order_item.price == variant.price:
        consistency_checks.append("✅ Price consistency")
    else:
        consistency_checks.append("❌ Price mismatch")
    
    # Check if order has Printify order ID
    if order_item.printify_order_id:
        consistency_checks.append("✅ Printify order ID stored")
    else:
        consistency_checks.append("❌ Printify order ID missing")
    
    print(f"🔍 Data Consistency Checks:")
    for check in consistency_checks:
        print(f"   {check}")
    
    all_consistent = all("✅" in check for check in consistency_checks)
    
    if not all_consistent:
        print(f"❌ Data consistency issues found!")
        return False
    
    print(f"✅ All data consistency checks passed")
    
    # Summary
    print(f"\n📊 SYNCHRONIZATION SUMMARY:")
    print(f"✅ Django order created successfully")
    print(f"✅ Printify order placement working")
    print(f"✅ Payment success handler working")
    print(f"✅ Printify order ID stored in Django")
    print(f"✅ Data consistency maintained")
    
    print(f"\n🎉 ALL TESTS PASSED!")
    print("✅ Order-Printify synchronization is working correctly")
    
    # Cleanup
    print(f"\n🧹 Cleaning up test data...")
    user.delete()
    
    return True

if __name__ == "__main__":
    try:
        success = test_order_printify_synchronization()
        if success:
            print("\n✅ Order-Printify synchronization test completed successfully!")
            sys.exit(0)
        else:
            print("\n❌ Order-Printify synchronization test failed!")
            sys.exit(1)
    except Exception as e:
        print(f"\n💥 Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
