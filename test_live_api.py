#!/usr/bin/env python
"""
Test the live API endpoint
"""
import requests
import json

def test_cart_api():
    """Test the cart API endpoint"""
    print("🌐 TESTING LIVE CART API")
    print("=" * 50)
    
    # First, let's try to get a token
    login_url = "http://127.0.0.1:8001/api/auth/login/"
    login_data = {
        "username": "phinihas",
        "password": "your_password_here"  # You'll need to provide the actual password
    }
    
    print("🔐 Attempting to login...")
    try:
        # Try to login (this might fail if we don't have the password)
        response = requests.post(login_url, json=login_data)
        print(f"Login response status: {response.status_code}")
        
        if response.status_code == 200:
            token_data = response.json()
            access_token = token_data.get('access')
            print(f"✅ Login successful, got token")
            
            # Test cart API with token
            cart_url = "http://127.0.0.1:8001/api/cart/"
            headers = {
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json"
            }
            
            print(f"\n📡 Testing cart API...")
            cart_response = requests.get(cart_url, headers=headers)
            print(f"Cart API status: {cart_response.status_code}")
            
            if cart_response.status_code == 200:
                cart_data = cart_response.json()
                print(f"✅ Cart API successful")
                print(f"\n📄 CART API RESPONSE:")
                print(json.dumps(cart_data, indent=2))
                
                # Check variant information
                items = cart_data.get('items', [])
                print(f"\n🔍 VARIANT ANALYSIS:")
                for i, item in enumerate(items, 1):
                    print(f"   Item {i}:")
                    print(f"      Product: {item.get('product', {}).get('name')}")
                    print(f"      Variant ID: {item.get('variant_id')}")
                    print(f"      Variant Details: {item.get('variant_details')}")
                    print(f"      Variant Price: {item.get('variant_price')}")
                    
                    if item.get('variant_details'):
                        vd = item.get('variant_details')
                        print(f"      ✅ Has variant details:")
                        print(f"         Color: {vd.get('color')}")
                        print(f"         Size: {vd.get('size')}")
                        print(f"         Price: ₹{vd.get('price')}")
                    else:
                        print(f"      ❌ Missing variant details")
            else:
                print(f"❌ Cart API failed: {cart_response.text}")
        else:
            print(f"❌ Login failed: {response.text}")
            print(f"⚠️ Trying without authentication...")
            
            # Try cart API without auth (might work for testing)
            cart_url = "http://127.0.0.1:8001/api/cart/"
            cart_response = requests.get(cart_url)
            print(f"Cart API (no auth) status: {cart_response.status_code}")
            print(f"Response: {cart_response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection failed - server might not be running on port 8001")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

def test_products_api():
    """Test products API to see variant structure"""
    print(f"\n🛍️ TESTING PRODUCTS API")
    print("-" * 30)
    
    try:
        products_url = "http://127.0.0.1:8001/api/products/"
        response = requests.get(products_url)
        print(f"Products API status: {response.status_code}")
        
        if response.status_code == 200:
            products_data = response.json()
            results = products_data.get('results', [])
            
            if results:
                product = results[0]  # Get first product
                print(f"📦 Sample Product: {product.get('name')}")
                print(f"   Variants: {len(product.get('variants', []))}")
                
                variants = product.get('variants', [])[:2]  # Show first 2 variants
                for i, variant in enumerate(variants, 1):
                    print(f"   Variant {i}:")
                    print(f"      ID: {variant.get('id')}")
                    print(f"      Variant ID: {variant.get('variant_id')}")
                    print(f"      Title: {variant.get('title')}")
                    print(f"      Color: {variant.get('color')}")
                    print(f"      Size: {variant.get('size')}")
                    print(f"      Price: ₹{variant.get('price')}")
        else:
            print(f"❌ Products API failed: {response.text}")
            
    except Exception as e:
        print(f"❌ Error testing products API: {str(e)}")

if __name__ == '__main__':
    test_cart_api()
    test_products_api()
