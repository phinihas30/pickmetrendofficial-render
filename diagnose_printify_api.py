#!/usr/bin/env python
"""
Comprehensive Printify API Diagnostic Tool
This script diagnoses issues with fetching product images from Printify API
"""
import os
import sys
import django
import requests
import json
from pathlib import Path
from datetime import datetime

# Add the project directory to Python path
project_dir = Path(__file__).parent
sys.path.insert(0, str(project_dir))

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

from django.conf import settings
from printify.api_client import PrintifyAPIClient
from printify.models import PrintifyProduct
from products.models import Product, ProductImage

def test_api_credentials():
    """Test Printify API credentials and permissions"""
    print("🔑 Testing Printify API Credentials")
    print("=" * 60)
    
    # Check if API token is configured
    api_token = getattr(settings, 'PRINTIFY_API_TOKEN', None)
    shop_id = getattr(settings, 'PRINTIFY_SHOP_ID', None)
    
    print(f"API Token configured: {'✅ Yes' if api_token else '❌ No'}")
    print(f"Shop ID configured: {'✅ Yes' if shop_id else '❌ No'}")
    
    if api_token:
        print(f"Token length: {len(api_token)} characters")
        print(f"Token starts with: {api_token[:20]}...")
    
    if not api_token or not shop_id:
        print("❌ Missing required Printify configuration")
        return False, None, None
    
    return True, api_token, shop_id

def test_api_connectivity():
    """Test basic API connectivity"""
    print("\n🌐 Testing API Connectivity")
    print("=" * 60)
    
    try:
        client = PrintifyAPIClient()
        
        # Test 1: Get shops
        print("Testing shops endpoint...")
        shops = client.get_shops()
        print(f"✅ Shops endpoint working: {len(shops)} shops found")
        
        # Test 2: Get specific shop products
        shop_id = settings.PRINTIFY_SHOP_ID
        print(f"\nTesting products endpoint for shop {shop_id}...")
        products = client.get_products(shop_id)
        
        if isinstance(products, dict) and 'data' in products:
            products = products['data']
        
        print(f"✅ Products endpoint working: {len(products)} products found")
        
        return True, products
        
    except Exception as e:
        print(f"❌ API connectivity failed: {str(e)}")
        return False, None

def test_direct_api_call():
    """Test direct API call without using the client"""
    print("\n🔧 Testing Direct API Call")
    print("=" * 60)
    
    api_token = settings.PRINTIFY_API_TOKEN
    shop_id = settings.PRINTIFY_SHOP_ID
    
    headers = {
        'Authorization': f'Bearer {api_token}',
        'Content-Type': 'application/json',
        'User-Agent': 'PickMeTrend-Diagnostic/1.0'
    }
    
    url = f"https://api.printify.com/v1/shops/{shop_id}/products.json"
    
    try:
        print(f"Making request to: {url}")
        response = requests.get(url, headers=headers, timeout=30)
        
        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Direct API call successful")
            print(f"Response type: {type(data)}")
            
            if isinstance(data, dict):
                print(f"Response keys: {list(data.keys())}")
                if 'data' in data:
                    products = data['data']
                    print(f"Products in data: {len(products)}")
                else:
                    products = data
            else:
                products = data
                print(f"Products count: {len(products)}")
            
            return True, products
        else:
            print(f"❌ API call failed with status {response.status_code}")
            print(f"Response: {response.text}")
            return False, None
            
    except Exception as e:
        print(f"❌ Direct API call failed: {str(e)}")
        return False, None

def test_product_images(products):
    """Test fetching images for specific products"""
    print("\n🖼️ Testing Product Images")
    print("=" * 60)
    
    if not products or len(products) == 0:
        print("❌ No products available to test")
        return
    
    client = PrintifyAPIClient()
    shop_id = settings.PRINTIFY_SHOP_ID
    
    # Test first 3 products
    test_products = products[:3]
    
    for i, product in enumerate(test_products):
        product_id = product.get('id')
        title = product.get('title', 'Unknown')
        
        print(f"\nTesting Product {i+1}: {title} (ID: {product_id})")
        print("-" * 40)
        
        try:
            # Get detailed product info
            detailed_product = client.get_product(shop_id, product_id)
            
            # Check images
            images = detailed_product.get('images', [])
            print(f"Images found: {len(images)}")
            
            if images:
                for j, image in enumerate(images[:3]):  # Test first 3 images
                    image_url = image.get('src')
                    if image_url:
                        print(f"  Image {j+1}: {image_url[:80]}...")
                        
                        # Test image accessibility
                        try:
                            img_response = requests.head(image_url, timeout=10)
                            if img_response.status_code == 200:
                                print(f"    ✅ Image accessible (Status: {img_response.status_code})")
                            else:
                                print(f"    ❌ Image not accessible (Status: {img_response.status_code})")
                        except Exception as img_error:
                            print(f"    ❌ Image test failed: {str(img_error)}")
                    else:
                        print(f"  Image {j+1}: ❌ No URL found")
            else:
                print("  ❌ No images found for this product")
                
        except Exception as e:
            print(f"  ❌ Error fetching product details: {str(e)}")

def test_rate_limits():
    """Test for rate limiting issues"""
    print("\n⏱️ Testing Rate Limits")
    print("=" * 60)
    
    client = PrintifyAPIClient()
    
    # Make multiple rapid requests to test rate limiting
    for i in range(5):
        try:
            start_time = datetime.now()
            shops = client.get_shops()
            end_time = datetime.now()
            
            response_time = (end_time - start_time).total_seconds()
            print(f"Request {i+1}: ✅ Success ({response_time:.2f}s)")
            
        except Exception as e:
            print(f"Request {i+1}: ❌ Failed - {str(e)}")
            if "rate limit" in str(e).lower() or "429" in str(e):
                print("🚨 Rate limiting detected!")
                return False
    
    print("✅ No rate limiting issues detected")
    return True

def test_database_sync():
    """Test database synchronization"""
    print("\n💾 Testing Database Sync")
    print("=" * 60)
    
    # Check PrintifyProduct model
    printify_products = PrintifyProduct.objects.all()
    print(f"PrintifyProduct records: {printify_products.count()}")
    
    # Check Product model
    products = Product.objects.all()
    print(f"Product records: {products.count()}")
    
    # Check ProductImage model
    product_images = ProductImage.objects.all()
    print(f"ProductImage records: {product_images.count()}")
    
    # Check for products with images
    products_with_images = Product.objects.filter(images__isnull=False).distinct()
    print(f"Products with images: {products_with_images.count()}")
    
    # Check for broken image URLs
    broken_images = 0
    for image in product_images:
        if image.image_url:
            try:
                response = requests.head(image.image_url, timeout=5)
                if response.status_code != 200:
                    broken_images += 1
            except:
                broken_images += 1
    
    print(f"Broken image URLs: {broken_images}")

def generate_fix_recommendations(api_working, products_found, images_working):
    """Generate fix recommendations based on test results"""
    print("\n💡 Fix Recommendations")
    print("=" * 60)
    
    if not api_working:
        print("🔧 API Connection Issues:")
        print("  1. Verify PRINTIFY_API_TOKEN is correct and not expired")
        print("  2. Check if API token has required permissions:")
        print("     - shops.read")
        print("     - products.read")
        print("     - catalog.read")
        print("  3. Verify PRINTIFY_SHOP_ID is correct")
        print("  4. Check network connectivity and firewall settings")
        
    elif not products_found:
        print("🔧 No Products Found:")
        print("  1. Verify shop has products published")
        print("  2. Check if shop ID is correct")
        print("  3. Ensure products are not archived")
        
    elif not images_working:
        print("🔧 Image Issues:")
        print("  1. Re-sync products to get latest image URLs")
        print("  2. Check if Printify image URLs have changed")
        print("  3. Implement image URL validation before saving")
        print("  4. Add fallback images for broken URLs")
        
    print("\n🚀 Immediate Actions:")
    print("  1. Run: python manage.py sync_printify_products --shop_id YOUR_SHOP_ID")
    print("  2. Run: python fix_all_product_images.py")
    print("  3. Check Django logs for detailed error messages")
    print("  4. Test frontend image display after fixes")

def main():
    """Main diagnostic function"""
    print("🔍 Printify API Image Fetching Diagnostic Tool")
    print("=" * 60)
    print(f"Timestamp: {datetime.now()}")
    print(f"Django Debug Mode: {settings.DEBUG}")
    
    # Test 1: Credentials
    creds_ok, api_token, shop_id = test_api_credentials()
    if not creds_ok:
        return
    
    # Test 2: API Connectivity
    api_ok, products = test_api_connectivity()
    
    # Test 3: Direct API Call (if client fails)
    if not api_ok:
        print("\n🔄 Trying direct API call...")
        api_ok, products = test_direct_api_call()
    
    # Test 4: Product Images
    images_ok = True
    if api_ok and products:
        test_product_images(products)
    else:
        images_ok = False
    
    # Test 5: Rate Limits
    if api_ok:
        test_rate_limits()
    
    # Test 6: Database Sync
    test_database_sync()
    
    # Generate recommendations
    generate_fix_recommendations(api_ok, bool(products), images_ok)
    
    print(f"\n📊 Diagnostic Summary:")
    print(f"  API Credentials: {'✅' if creds_ok else '❌'}")
    print(f"  API Connectivity: {'✅' if api_ok else '❌'}")
    print(f"  Products Found: {'✅' if products else '❌'}")
    print(f"  Images Working: {'✅' if images_ok else '❌'}")

if __name__ == '__main__':
    main()
