#!/usr/bin/env python
"""
Comprehensive analysis of product image fetching in Django backend
"""
import os
import sys
import django
import requests
from pathlib import Path

# Add the project directory to Python path
project_dir = Path(__file__).parent
sys.path.insert(0, str(project_dir))

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

from products.models import Product, ProductImage
from products.serializers import ProductListSerializer, ProductDetailSerializer
from django.test import RequestFactory
import json

def analyze_product_model():
    """Analyze Product model and image relationships"""
    print("🔍 PRODUCT MODEL ANALYSIS")
    print("=" * 60)
    
    products = Product.objects.all()
    print(f"Total products: {products.count()}")
    
    for product in products:
        print(f"\n📦 Product: {product.name[:50]}...")
        print(f"  ID: {product.id}")
        print(f"  Slug: {product.slug}")
        print(f"  Printify ID: {product.printify_id}")
        
        # Check images
        images = product.images.all()
        print(f"  Total images: {images.count()}")
        
        for i, img in enumerate(images[:3]):  # Show first 3 images
            print(f"    Image {i+1}:")
            print(f"      ID: {img.id}")
            print(f"      image_url: {img.image_url[:80] if img.image_url else 'None'}...")
            print(f"      image field: {img.image}")
            print(f"      alt_text: {img.alt_text}")
            print(f"      is_primary: {img.is_primary}")
        
        # Test main_image property
        main_img = product.main_image
        print(f"  main_image property: {main_img[:80] if main_img else 'None'}...")

def analyze_serializer_output():
    """Analyze what the serializers are actually returning"""
    print(f"\n🔧 SERIALIZER OUTPUT ANALYSIS")
    print("=" * 60)
    
    # Create a mock request for context
    factory = RequestFactory()
    request = factory.get('/api/products/items/')
    
    products = Product.objects.all()[:3]  # Test first 3 products
    
    for product in products:
        print(f"\n📦 Testing serializer for: {product.name[:50]}...")
        
        # Test ProductListSerializer
        list_serializer = ProductListSerializer(product, context={'request': request})
        list_data = list_serializer.data
        
        print(f"  ProductListSerializer main_image:")
        if list_data.get('main_image'):
            main_img = list_data['main_image']
            print(f"    ID: {main_img.get('id')}")
            print(f"    Image URL: {main_img.get('image', '')[:80]}...")
            print(f"    Alt text: {main_img.get('alt_text')}")
        else:
            print(f"    None")
        
        # Test ProductDetailSerializer
        detail_serializer = ProductDetailSerializer(product, context={'request': request})
        detail_data = detail_serializer.data
        
        print(f"  ProductDetailSerializer images:")
        images = detail_data.get('images', [])
        print(f"    Total images: {len(images)}")
        
        for i, img in enumerate(images[:2]):  # Show first 2
            print(f"      Image {i+1}: {img.get('image', '')[:80]}...")

def test_api_endpoints():
    """Test the actual API endpoints"""
    print(f"\n🌐 API ENDPOINT TESTING")
    print("=" * 60)
    
    endpoints = [
        'http://localhost:8000/api/products/items/',
        'http://localhost:8000/api/products/categories/',
    ]
    
    for endpoint in endpoints:
        print(f"\n🔗 Testing: {endpoint}")
        try:
            response = requests.get(endpoint, timeout=10)
            print(f"  Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                
                if 'results' in data:
                    results = data['results']
                    print(f"  Results count: {len(results)}")
                    
                    if results and endpoint.endswith('items/'):
                        # Check first product's main_image
                        first_product = results[0]
                        main_image = first_product.get('main_image')
                        
                        print(f"  First product: {first_product.get('name', '')[:40]}...")
                        if main_image:
                            print(f"  Main image URL: {main_image.get('image', '')[:80]}...")
                            print(f"  Main image accessible: Testing...")
                            
                            # Test image accessibility
                            img_url = main_image.get('image')
                            if img_url:
                                try:
                                    img_response = requests.head(img_url, timeout=5)
                                    print(f"    Image status: {img_response.status_code}")
                                except Exception as e:
                                    print(f"    Image error: {str(e)}")
                        else:
                            print(f"  No main_image found!")
                else:
                    print(f"  Direct results: {len(data) if isinstance(data, list) else 'Not a list'}")
            else:
                print(f"  Error: {response.text[:200]}")
                
        except Exception as e:
            print(f"  Exception: {str(e)}")

def check_image_url_patterns():
    """Check patterns in image URLs"""
    print(f"\n🖼️ IMAGE URL PATTERN ANALYSIS")
    print("=" * 60)
    
    all_images = ProductImage.objects.all()
    
    url_patterns = {}
    total_images = all_images.count()
    
    print(f"Total ProductImage records: {total_images}")
    
    for img in all_images:
        if img.image_url:
            # Extract domain
            try:
                from urllib.parse import urlparse
                parsed = urlparse(img.image_url)
                domain = parsed.netloc
                
                if domain in url_patterns:
                    url_patterns[domain] += 1
                else:
                    url_patterns[domain] = 1
            except:
                pass
    
    print(f"\nURL Domain Distribution:")
    for domain, count in sorted(url_patterns.items(), key=lambda x: x[1], reverse=True):
        percentage = (count / total_images) * 100
        print(f"  {domain}: {count} images ({percentage:.1f}%)")
    
    # Check for broken patterns
    print(f"\nSample URLs (first 5):")
    for i, img in enumerate(all_images[:5]):
        if img.image_url:
            print(f"  {i+1}. {img.image_url[:100]}...")

def check_serializer_issues():
    """Check for potential serializer issues"""
    print(f"\n⚠️ POTENTIAL SERIALIZER ISSUES")
    print("=" * 60)
    
    # Check for products without images
    products_without_images = Product.objects.filter(images__isnull=True)
    print(f"Products without any images: {products_without_images.count()}")
    
    # Check for images without URLs
    images_without_urls = ProductImage.objects.filter(image_url__isnull=True, image='')
    print(f"ProductImages without URLs: {images_without_urls.count()}")
    
    # Check for products with images but no primary image
    products_no_primary = []
    for product in Product.objects.all():
        if product.images.exists() and not product.images.filter(is_primary=True).exists():
            products_no_primary.append(product)
    
    print(f"Products with images but no primary image: {len(products_no_primary)}")
    
    # Check main_image property for all products
    print(f"\nTesting main_image property for all products:")
    for product in Product.objects.all():
        main_img = product.main_image
        has_main_image = main_img is not None
        print(f"  {product.name[:30]}...: {'✅' if has_main_image else '❌'}")

def generate_recommendations():
    """Generate recommendations based on analysis"""
    print(f"\n💡 RECOMMENDATIONS")
    print("=" * 60)
    
    # Count issues
    total_products = Product.objects.count()
    products_with_images = Product.objects.filter(images__isnull=False).distinct().count()
    total_images = ProductImage.objects.count()
    images_with_urls = ProductImage.objects.filter(image_url__isnull=False).count()
    
    print(f"Summary:")
    print(f"  Total products: {total_products}")
    print(f"  Products with images: {products_with_images}")
    print(f"  Total images: {total_images}")
    print(f"  Images with URLs: {images_with_urls}")
    
    # Calculate percentages
    products_with_images_pct = (products_with_images / total_products) * 100 if total_products > 0 else 0
    images_with_urls_pct = (images_with_urls / total_images) * 100 if total_images > 0 else 0
    
    print(f"\nHealth Check:")
    print(f"  Products with images: {products_with_images_pct:.1f}%")
    print(f"  Images with URLs: {images_with_urls_pct:.1f}%")
    
    if products_with_images_pct == 100 and images_with_urls_pct == 100:
        print(f"\n✅ EXCELLENT: Backend image system is working perfectly!")
        print(f"   All products have images and all images have valid URLs.")
        print(f"   If frontend still shows issues, the problem is in:")
        print(f"   1. Frontend React components")
        print(f"   2. Browser caching")
        print(f"   3. Network connectivity")
        print(f"   4. CORS configuration")
    elif products_with_images_pct > 90:
        print(f"\n✅ GOOD: Most products have images")
        print(f"   Consider adding images to remaining products")
    else:
        print(f"\n⚠️ ISSUES DETECTED:")
        if products_with_images_pct < 90:
            print(f"   - Many products missing images")
        if images_with_urls_pct < 90:
            print(f"   - Many images missing URLs")
        print(f"   - Run image sync process")

def main():
    """Main analysis function"""
    print("🔍 COMPREHENSIVE PRODUCT IMAGE ANALYSIS")
    print("=" * 60)
    
    analyze_product_model()
    analyze_serializer_output()
    test_api_endpoints()
    check_image_url_patterns()
    check_serializer_issues()
    generate_recommendations()
    
    print(f"\n" + "=" * 60)
    print("🎯 ANALYSIS COMPLETE")
    print("=" * 60)

if __name__ == '__main__':
    main()
