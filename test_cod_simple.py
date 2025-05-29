#!/usr/bin/env python3
"""
Simple test to verify COD restriction is working.
"""

import os
import sys
import django

# Add the project directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

from django.test import TestCase, override_settings
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from products.models import Product

@override_settings(ALLOWED_HOSTS=['testserver', 'localhost', '127.0.0.1'])
class CODRestrictionTest(TestCase):
    def setUp(self):
        # Clean up any existing test user
        User.objects.filter(username='testuser').delete()

        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        # Get or create a product for testing
        self.product = Product.objects.first()
        if not self.product:
            print("No products found for testing")
            return

    def test_cod_restriction(self):
        """Test that COD orders are rejected"""
        print("🧪 Testing COD restriction...")

        if not self.product:
            print("❌ No product available for testing")
            return

        # Add item to cart first
        cart_data = {
            'product_id': str(self.product.id),
            'quantity': 1
        }

        response = self.client.post('/api/orders/cart/add/', cart_data, format='json')
        print(f"Add to cart response: {response.status_code}")

        if response.status_code != 200:
            print(f"❌ Failed to add item to cart: {response.status_code}")
            return

        # Try to create order with COD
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

        response = self.client.post('/api/orders/create_from_cart/', order_data, format='json')

        print(f"COD order response status: {response.status_code}")

        if response.status_code == 400:
            response_data = response.json()
            error_detail = response_data.get('detail', '')
            print(f"Error message: {error_detail}")

            if 'Cash on Delivery' in error_detail and 'not available' in error_detail:
                print("✅ COD restriction working correctly!")
                return True
            else:
                print("❌ Wrong error message for COD restriction")
                return False
        else:
            print(f"❌ COD order was not rejected! Status: {response.status_code}")
            return False

def run_test():
    """Run the COD restriction test"""
    print("🧪 TESTING COD RESTRICTION")
    print("=" * 40)

    test_case = CODRestrictionTest()
    test_case.setUp()

    if test_case.product:
        result = test_case.test_cod_restriction()
        if result:
            print("\n🎉 COD restriction test PASSED!")
            return True
        else:
            print("\n❌ COD restriction test FAILED!")
            return False
    else:
        print("\n❌ No products available for testing")
        return False

if __name__ == "__main__":
    try:
        success = run_test()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n💥 Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
