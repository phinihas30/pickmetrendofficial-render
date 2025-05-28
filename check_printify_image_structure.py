#!/usr/bin/env python
"""
Check the actual structure of images returned by Printify API
"""
import os
import sys
import django
from pathlib import Path
import json

# Add the project directory to Python path
project_dir = Path(__file__).parent
sys.path.insert(0, str(project_dir))

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

from printify.api_client import PrintifyAPIClient
from printify.models import PrintifyProduct

def check_printify_image_structure():
    """Check what structure Printify API actually returns for images"""
    print("🔍 CHECKING PRINTIFY API IMAGE STRUCTURE")
    print("=" * 60)
    
    try:
        client = PrintifyAPIClient()
        shop_id = "22150635"
        
        # Get first PrintifyProduct
        printify_product = PrintifyProduct.objects.first()
        if not printify_product:
            print("❌ No PrintifyProduct found in database")
            return
        
        print(f"Testing product: {printify_product.title}")
        print(f"Printify ID: {printify_product.printify_id}")
        
        # Get detailed product from API
        print(f"\n🌐 Fetching product details from Printify API...")
        detailed_product = client.get_product(shop_id, printify_product.printify_id)
        
        # Check images structure
        images = detailed_product.get('images', [])
        print(f"✅ Found {len(images)} images in API response")
        
        if images:
            print(f"\n📋 FIRST IMAGE STRUCTURE:")
            print("=" * 40)
            first_image = images[0]
            print(json.dumps(first_image, indent=2))
            
            print(f"\n🔑 ALL KEYS IN FIRST IMAGE:")
            print("=" * 40)
            for key, value in first_image.items():
                print(f"  {key}: {type(value).__name__} = {str(value)[:100]}...")
            
            # Check what field contains the actual image URL
            print(f"\n🖼️ POTENTIAL IMAGE URL FIELDS:")
            print("=" * 40)
            url_fields = ['src', 'url', 'image_url', 'image', 'file_url', 'mockup_url']
            for field in url_fields:
                if field in first_image:
                    value = first_image[field]
                    print(f"  ✅ {field}: {value}")
                else:
                    print(f"  ❌ {field}: Not found")
            
            # Check all images for consistency
            print(f"\n📊 CHECKING ALL {len(images)} IMAGES:")
            print("=" * 40)
            for i, img in enumerate(images[:5]):  # Check first 5
                print(f"  Image {i+1}:")
                for field in url_fields:
                    if field in img:
                        print(f"    {field}: {img[field][:80]}...")
                        break
                else:
                    print(f"    No URL field found!")
        
        else:
            print("❌ No images found in API response")
        
        # Also check what's stored in PrintifyProduct.images_json
        print(f"\n💾 STORED IMAGES_JSON IN DATABASE:")
        print("=" * 40)
        if printify_product.images_json:
            stored_images = printify_product.images_json
            if isinstance(stored_images, list) and stored_images:
                print(f"Found {len(stored_images)} stored images")
                print("First stored image:")
                print(json.dumps(stored_images[0], indent=2))
            else:
                print(f"Stored images_json: {stored_images}")
        else:
            print("No images_json stored in database")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

def check_current_product_images():
    """Check what's currently in ProductImage table"""
    print(f"\n📦 CURRENT PRODUCT IMAGES IN DATABASE:")
    print("=" * 60)
    
    from products.models import Product, ProductImage
    
    products = Product.objects.all()
    for product in products:
        images = product.images.all()
        print(f"\n📦 {product.name[:50]}...")
        print(f"  Total images: {images.count()}")
        
        for i, img in enumerate(images[:3]):
            print(f"    Image {i+1}:")
            print(f"      image_url: {img.image_url[:80] if img.image_url else 'None'}...")
            print(f"      image field: {img.image}")
            print(f"      is_primary: {img.is_primary}")

def main():
    """Main function"""
    check_printify_image_structure()
    check_current_product_images()
    
    print(f"\n" + "=" * 60)
    print("🎯 ANALYSIS COMPLETE")
    print("=" * 60)

if __name__ == '__main__':
    main()
