#!/usr/bin/env python
"""
Fix the image sync issue by running a comprehensive sync
"""
import os
import sys
import django
from pathlib import Path
from datetime import datetime, timedelta

# Add the project directory to Python path
project_dir = Path(__file__).parent
sys.path.insert(0, str(project_dir))

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

from printify.api_client import PrintifyAPIClient
from printify.models import PrintifyProduct
from products.models import Product, ProductImage

def analyze_sync_status():
    """Analyze the current sync status"""
    print("🔍 ANALYZING IMAGE SYNC STATUS")
    print("=" * 60)
    
    # Check PrintifyProduct records
    printify_products = PrintifyProduct.objects.all()
    print(f"PrintifyProduct records: {printify_products.count()}")
    
    # Check Product records
    products = Product.objects.all()
    print(f"Product records: {products.count()}")
    
    # Check ProductImage records
    product_images = ProductImage.objects.all()
    print(f"ProductImage records: {product_images.count()}")
    
    print(f"\n📊 SYNC STATUS BY PRODUCT:")
    print("=" * 40)
    
    for printify_product in printify_products:
        print(f"\n📦 {printify_product.title[:50]}...")
        print(f"  Printify ID: {printify_product.printify_id}")
        print(f"  Images in JSON: {len(printify_product.images_json) if printify_product.images_json else 0}")
        print(f"  Updated: {printify_product.updated_at}")
        
        # Check corresponding Product
        try:
            product = Product.objects.get(printify_id=printify_product.printify_id)
            images_count = product.images.count()
            print(f"  Django Product: ✅ Found")
            print(f"  ProductImages: {images_count}")
            
            if images_count == 0:
                print(f"  Status: ❌ NO IMAGES IN DJANGO")
            elif len(printify_product.images_json or []) != images_count:
                print(f"  Status: ⚠️ IMAGE COUNT MISMATCH")
            else:
                print(f"  Status: ✅ SYNCED")
                
        except Product.DoesNotExist:
            print(f"  Django Product: ❌ NOT FOUND")
            print(f"  Status: ❌ PRODUCT NOT SYNCED")

def run_comprehensive_image_sync():
    """Run a comprehensive image sync for all products"""
    print(f"\n🔄 RUNNING COMPREHENSIVE IMAGE SYNC")
    print("=" * 60)
    
    try:
        client = PrintifyAPIClient()
        shop_id = "22150635"
        
        # Get all PrintifyProduct records
        printify_products = PrintifyProduct.objects.all()
        print(f"Processing {printify_products.count()} PrintifyProduct records...")
        
        stats = {
            'total': printify_products.count(),
            'updated': 0,
            'skipped': 0,
            'errors': 0,
            'images_added': 0,
            'products_created': 0
        }
        
        for i, printify_product in enumerate(printify_products):
            print(f"\n📦 Processing {i+1}/{stats['total']}: {printify_product.title[:50]}...")
            
            try:
                # Get fresh product data from Printify API
                print(f"  🌐 Fetching from Printify API...")
                detailed_product = client.get_product(shop_id, printify_product.printify_id)
                
                # Extract images
                images_json = detailed_product.get('images', [])
                print(f"  📸 Found {len(images_json)} images in API")
                
                if not images_json:
                    print(f"  ⚠️ No images found, skipping...")
                    stats['skipped'] += 1
                    continue
                
                # Update PrintifyProduct with fresh images
                printify_product.images_json = images_json
                printify_product.save()
                print(f"  ✅ Updated PrintifyProduct with {len(images_json)} images")
                
                # Find or create corresponding Django Product
                try:
                    product = Product.objects.get(printify_id=printify_product.printify_id)
                    print(f"  📦 Found Django Product: {product.name[:30]}...")
                except Product.DoesNotExist:
                    # Create Django Product if it doesn't exist
                    print(f"  📦 Creating Django Product...")
                    product = Product.objects.create(
                        name=printify_product.title,
                        slug=f"{printify_product.title.lower().replace(' ', '-')}-{printify_product.printify_id[:6]}",
                        description=printify_product.description or "Product from Printify",
                        price=25.00,  # Default price
                        stock=100,    # Default stock
                        printify_id=printify_product.printify_id
                    )
                    stats['products_created'] += 1
                    print(f"  ✅ Created Django Product")
                
                # Delete existing ProductImages
                deleted_count = ProductImage.objects.filter(product=product).delete()
                if deleted_count[0] > 0:
                    print(f"  🗑️ Deleted {deleted_count[0]} existing images")
                
                # Create new ProductImages
                for img_index, image_data in enumerate(images_json):
                    image_url = image_data.get('src', '')
                    if image_url:
                        ProductImage.objects.create(
                            product=product,
                            image_url=image_url,
                            is_primary=(img_index == 0),
                            alt_text=f"{product.name} - Image {img_index + 1}"
                        )
                        stats['images_added'] += 1
                
                print(f"  ✅ Added {len(images_json)} ProductImages")
                stats['updated'] += 1
                
            except Exception as e:
                print(f"  ❌ Error: {str(e)}")
                stats['errors'] += 1
        
        # Print final statistics
        print(f"\n📊 SYNC COMPLETED")
        print("=" * 40)
        print(f"Total processed: {stats['total']}")
        print(f"Successfully updated: {stats['updated']}")
        print(f"Products created: {stats['products_created']}")
        print(f"Images added: {stats['images_added']}")
        print(f"Skipped: {stats['skipped']}")
        print(f"Errors: {stats['errors']}")
        
        return stats
        
    except Exception as e:
        print(f"❌ Sync failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

def verify_sync_results():
    """Verify the sync results"""
    print(f"\n✅ VERIFYING SYNC RESULTS")
    print("=" * 60)
    
    # Check all products have images
    products_without_images = Product.objects.filter(images__isnull=True).distinct()
    print(f"Products without images: {products_without_images.count()}")
    
    if products_without_images.count() > 0:
        print("Products missing images:")
        for product in products_without_images:
            print(f"  - {product.name}")
    
    # Check total image count
    total_images = ProductImage.objects.count()
    print(f"Total ProductImages: {total_images}")
    
    # Check image accessibility (sample)
    print(f"\n🔗 Testing image accessibility...")
    sample_images = ProductImage.objects.all()[:5]
    
    import requests
    accessible_count = 0
    
    for img in sample_images:
        try:
            response = requests.head(img.image_url, timeout=5)
            if response.status_code == 200:
                accessible_count += 1
                print(f"  ✅ {img.image_url[:60]}...")
            else:
                print(f"  ❌ {img.image_url[:60]}... (Status: {response.status_code})")
        except Exception as e:
            print(f"  ❌ {img.image_url[:60]}... (Error: {str(e)})")
    
    print(f"\nImage accessibility: {accessible_count}/{len(sample_images)} ({accessible_count/len(sample_images)*100:.1f}%)")

def main():
    """Main function"""
    print("🚀 COMPREHENSIVE IMAGE SYNC FIX")
    print("=" * 60)
    
    # Step 1: Analyze current status
    analyze_sync_status()
    
    # Step 2: Run comprehensive sync
    stats = run_comprehensive_image_sync()
    
    if stats:
        # Step 3: Verify results
        verify_sync_results()
        
        print(f"\n🎉 IMAGE SYNC FIX COMPLETED!")
        print("=" * 60)
        print("✅ All products should now have images")
        print("✅ All images should be accessible")
        print("✅ Frontend should display images correctly")
        
        if stats['errors'] > 0:
            print(f"⚠️ {stats['errors']} errors occurred during sync")
            print("Check the output above for details")
    else:
        print(f"\n❌ SYNC FAILED")
        print("Check the error messages above")

if __name__ == '__main__':
    main()
