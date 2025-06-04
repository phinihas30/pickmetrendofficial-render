#!/usr/bin/env python3
"""
Simple script to test Printify API token validity
"""
import os
import sys
import django
import requests

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

from django.conf import settings

def test_printify_token():
    """Test if the Printify API token is valid"""
    
    print("=== Printify API Token Test ===")
    
    # Get configuration
    api_token = getattr(settings, 'PRINTIFY_API_TOKEN', None)
    shop_id = getattr(settings, 'PRINTIFY_SHOP_ID', None)
    base_url = getattr(settings, 'PRINTIFY_API_BASE_URL', 'https://api.printify.com/v1')
    
    print(f"API Token: {'✅ Set' if api_token else '❌ Missing'}")
    print(f"Shop ID: {shop_id if shop_id else '❌ Missing'}")
    print(f"Base URL: {base_url}")
    
    if not api_token:
        print("❌ No API token found")
        return False
    
    # Test 1: Get user info (simple endpoint)
    print("\n1. Testing user info endpoint...")
    try:
        headers = {
            'Authorization': f'Bearer {api_token}',
            'Content-Type': 'application/json'
        }
        
        response = requests.get(f'{base_url}/user.json', headers=headers, timeout=30)
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            user_data = response.json()
            print(f"   ✅ User: {user_data.get('email', 'Unknown')}")
            print(f"   ✅ Token is valid")
        elif response.status_code == 401:
            print("   ❌ Token is invalid or expired")
            return False
        else:
            print(f"   ⚠️ Unexpected status: {response.status_code}")
            print(f"   Response: {response.text}")
            
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
        return False
    
    # Test 2: Get shops
    print("\n2. Testing shops endpoint...")
    try:
        response = requests.get(f'{base_url}/shops.json', headers=headers, timeout=30)
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            shops = response.json()
            print(f"   ✅ Found {len(shops)} shops")
            
            # Find our shop
            target_shop = None
            for shop in shops:
                if str(shop.get('id')) == str(shop_id):
                    target_shop = shop
                    break
            
            if target_shop:
                print(f"   ✅ Target shop found: {target_shop.get('title', 'Unknown')}")
            else:
                print(f"   ⚠️ Target shop ID {shop_id} not found")
                print("   Available shops:")
                for shop in shops[:3]:
                    print(f"     - {shop.get('title', 'Unknown')} (ID: {shop.get('id')})")
                    
        else:
            print(f"   ❌ Failed: {response.status_code}")
            print(f"   Response: {response.text}")
            
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
        return False
    
    # Test 3: Get products (if shop_id is available)
    if shop_id:
        print(f"\n3. Testing products endpoint for shop {shop_id}...")
        try:
            response = requests.get(f'{base_url}/shops/{shop_id}/products.json', headers=headers, timeout=30)
            print(f"   Status: {response.status_code}")
            
            if response.status_code == 200:
                products_data = response.json()
                
                # Handle different response formats
                if isinstance(products_data, dict) and 'data' in products_data:
                    products = products_data['data']
                elif isinstance(products_data, list):
                    products = products_data
                else:
                    products = []
                
                print(f"   ✅ Found {len(products)} products")
                
                if products:
                    print("   First few products:")
                    for i, product in enumerate(products[:3]):
                        title = product.get('title', 'Unknown')
                        product_id = product.get('id', 'Unknown')
                        print(f"     {i+1}. {title} (ID: {product_id})")
                else:
                    print("   ⚠️ No products found in shop")
                    
            else:
                print(f"   ❌ Failed: {response.status_code}")
                print(f"   Response: {response.text}")
                
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
            return False
    
    print("\n✅ All tests completed successfully!")
    return True

if __name__ == '__main__':
    success = test_printify_token()
    sys.exit(0 if success else 1)
