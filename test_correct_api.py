#!/usr/bin/env python
"""
Test the correct API endpoints
"""
import requests
import json

def test_correct_endpoints():
    """Test the correct API endpoints"""
    print("🌐 TESTING CORRECT API ENDPOINTS")
    print("=" * 50)
    
    base_url = "http://127.0.0.1:8001"
    
    # Test API root
    print("🔍 Testing API root...")
    try:
        response = requests.get(f"{base_url}/api/")
        print(f"API root status: {response.status_code}")
        if response.status_code == 200:
            print(f"API root response: {response.json()}")
    except Exception as e:
        print(f"Error testing API root: {e}")
    
    # Test orders API
    print(f"\n🔍 Testing orders API...")
    try:
        response = requests.get(f"{base_url}/api/orders/")
        print(f"Orders API status: {response.status_code}")
        if response.status_code == 200:
            print(f"Orders API working")
        else:
            print(f"Orders API response: {response.text[:200]}...")
    except Exception as e:
        print(f"Error testing orders API: {e}")
    
    # Test cart API (correct path)
    print(f"\n🛒 Testing cart API (correct path)...")
    try:
        response = requests.get(f"{base_url}/api/orders/cart/")
        print(f"Cart API status: {response.status_code}")
        if response.status_code == 200:
            cart_data = response.json()
            print(f"✅ Cart API working!")
            print(f"Cart response: {json.dumps(cart_data, indent=2)}")
        elif response.status_code == 401:
            print(f"⚠️ Cart API requires authentication")
        else:
            print(f"Cart API response: {response.text[:200]}...")
    except Exception as e:
        print(f"Error testing cart API: {e}")
    
    # Test products API
    print(f"\n📦 Testing products API...")
    try:
        response = requests.get(f"{base_url}/api/products/")
        print(f"Products API status: {response.status_code}")
        if response.status_code == 200:
            products_data = response.json()
            print(f"✅ Products API working!")
            
            # Check if we have products with variants
            results = products_data.get('results', [])
            if results:
                product = results[0]
                variants = product.get('variants', [])
                print(f"Sample product: {product.get('name')}")
                print(f"Variants count: {len(variants)}")
                
                if variants:
                    variant = variants[0]
                    print(f"Sample variant:")
                    print(f"  ID: {variant.get('id')}")
                    print(f"  Variant ID: {variant.get('variant_id')}")
                    print(f"  Title: {variant.get('title')}")
                    print(f"  Color: {variant.get('color')}")
                    print(f"  Size: {variant.get('size')}")
                    print(f"  Price: ₹{variant.get('price')}")
        else:
            print(f"Products API error: {response.text[:200]}...")
    except Exception as e:
        print(f"Error testing products API: {e}")

def test_frontend_connection():
    """Test if frontend can connect to backend"""
    print(f"\n🌐 TESTING FRONTEND CONNECTION")
    print("-" * 30)
    
    # Check if frontend is running
    try:
        response = requests.get("http://localhost:3000", timeout=5)
        print(f"Frontend status: {response.status_code}")
        if response.status_code == 200:
            print("✅ Frontend is running")
        else:
            print("⚠️ Frontend returned non-200 status")
    except requests.exceptions.ConnectionError:
        print("❌ Frontend not running on port 3000")
    except Exception as e:
        print(f"Error checking frontend: {e}")
    
    # Check what backend URL frontend is using
    print(f"\n🔍 Frontend should be connecting to:")
    print(f"   Backend: http://127.0.0.1:8001")
    print(f"   Cart API: http://127.0.0.1:8001/api/orders/cart/")
    print(f"   Products API: http://127.0.0.1:8001/api/products/")

if __name__ == '__main__':
    test_correct_endpoints()
    test_frontend_connection()
