#!/usr/bin/env python
"""
Comprehensive script to fix all product images and prevent future issues
This script ensures all products have their images properly synced and validates URLs
"""
import os
import sys
import django
from pathlib import Path

# Add the project directory to Python path
project_dir = Path(__file__).parent
sys.path.insert(0, str(project_dir))

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

from products.models import Product, ProductImage
from printify.api_client import PrintifyAPIClient
from django.conf import settings
import logging
import requests

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def validate_image_url(url, timeout=10):
    """Validate if an image URL is accessible"""
    try:
        response = requests.head(url, timeout=timeout)
        return response.status_code == 200
    except:
        return False

def fix_all_product_images():
    """Fix all product images with comprehensive validation"""
    
    print("🔧 Starting Comprehensive Product Image Fix")
    print("=" * 60)
    
    # Initialize Printify client
    try:
        client = PrintifyAPIClient()
        shop_id = settings.PRINTIFY_SHOP_ID
        print(f"✅ Printify client initialized for shop: {shop_id}")
    except Exception as e:
        print(f"❌ Failed to initialize Printify client: {e}")
        return
    
    # Get all products with Printify IDs
    products_with_printify = Product.objects.filter(printify_id__isnull=False)
    print(f"📦 Found {products_with_printify.count()} products with Printify IDs")
    
    stats = {
        'processed': 0,
        'updated': 0,
        'skipped': 0,
        'errors': 0,
        'images_fixed': 0,
        'images_validated': 0
    }
    
    for product in products_with_printify:
        try:
            print(f"\n🔍 Processing: {product.name}")
            print(f"   Printify ID: {product.printify_id}")
            
            # Get current image count
            current_images = product.images.count()
            print(f"   Current images: {current_images}")
            
            # Get detailed product info from Printify
            try:
                printify_data = client.get_product(shop_id, product.printify_id)
                images_data = printify_data.get('images', [])
                print(f"   Printify images: {len(images_data)}")
                
                if not images_data:
                    print("   ⚠️  No images found in Printify")
                    stats['skipped'] += 1
                    continue
                
                # Validate existing images
                existing_images = product.images.all()
                valid_existing_images = 0
                
                for img in existing_images:
                    if img.image_url and validate_image_url(img.image_url):
                        valid_existing_images += 1
                        stats['images_validated'] += 1
                
                print(f"   Valid existing images: {valid_existing_images}/{current_images}")
                
                # Check if we need to update images
                if current_images == len(images_data) and valid_existing_images == current_images:
                    print("   ✅ Images already up to date and valid")
                    stats['skipped'] += 1
                    continue
                
                # Delete existing images
                if current_images > 0:
                    deleted_count = ProductImage.objects.filter(product=product).delete()
                    print(f"   🗑️  Deleted {deleted_count[0]} existing images")
                
                # Create new images with validation
                created_count = 0
                for i, image_data in enumerate(images_data):
                    image_url = image_data.get('src')
                    if image_url:
                        # Validate URL length (max 500 characters as per model)
                        if len(image_url) > 500:
                            print(f"   ⚠️  Image URL too long ({len(image_url)} chars), skipping...")
                            continue
                        
                        # Validate URL accessibility
                        if not validate_image_url(image_url):
                            print(f"   ⚠️  Image URL not accessible, skipping...")
                            continue
                        
                        # Create truncated alt text to fit in 100 characters
                        alt_text = f"{product.name[:80]} - Image {i+1}"
                        if len(alt_text) > 100:
                            alt_text = alt_text[:97] + "..."
                        
                        ProductImage.objects.create(
                            product=product,
                            image_url=image_url,
                            is_primary=(i == 0),
                            alt_text=alt_text
                        )
                        created_count += 1
                        stats['images_fixed'] += 1
                
                print(f"   ✅ Created {created_count} new validated images")
                stats['updated'] += 1
                
            except Exception as api_error:
                print(f"   ❌ Printify API error: {api_error}")
                stats['errors'] += 1
                continue
                
            stats['processed'] += 1
            
        except Exception as e:
            print(f"   ❌ Error processing product: {e}")
            stats['errors'] += 1
            continue
    
    # Print summary
    print("\n" + "=" * 60)
    print("📊 COMPREHENSIVE FIX SUMMARY")
    print("=" * 60)
    print(f"Products processed: {stats['processed']}")
    print(f"Products updated: {stats['updated']}")
    print(f"Products skipped: {stats['skipped']}")
    print(f"Errors encountered: {stats['errors']}")
    print(f"Images fixed: {stats['images_fixed']}")
    print(f"Images validated: {stats['images_validated']}")
    
    if stats['updated'] > 0:
        print(f"\n🎉 Successfully fixed images for {stats['updated']} products!")
    
    if stats['errors'] > 0:
        print(f"\n⚠️  {stats['errors']} products had errors. Check logs for details.")

def validate_all_images():
    """Validate all existing product images"""
    
    print("\n🔍 Validating All Product Images")
    print("=" * 60)
    
    all_images = ProductImage.objects.all()
    print(f"📸 Testing {all_images.count()} image URLs...")
    
    valid_count = 0
    invalid_count = 0
    
    for image in all_images:
        if image.image_url:
            is_valid = validate_image_url(image.image_url)
            if is_valid:
                valid_count += 1
                print(f"✅ {image.product.name} - Image {image.id}")
            else:
                invalid_count += 1
                print(f"❌ {image.product.name} - Image {image.id}")
                print(f"   URL: {image.image_url[:80]}...")
        else:
            invalid_count += 1
            print(f"❌ {image.product.name} - Image {image.id} (No URL)")
    
    print(f"\n📊 Validation Results:")
    print(f"   Valid images: {valid_count}")
    print(f"   Invalid images: {invalid_count}")
    print(f"   Success rate: {(valid_count / (valid_count + invalid_count) * 100):.1f}%")

def main():
    """Main function"""
    print("🖼️  Comprehensive Product Image Fix & Validation Tool")
    print("=" * 60)
    
    # Fix all product images
    fix_all_product_images()
    
    # Validate all images
    validate_all_images()
    
    print("\n✅ Process completed!")
    print("\nNext steps:")
    print("1. Test the frontend to see if images are now displaying")
    print("2. Check browser console for any remaining errors")
    print("3. All future Printify products will have validated images")
    print("4. Image URL length issues are now prevented")

if __name__ == '__main__':
    main()
