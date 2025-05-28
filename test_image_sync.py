#!/usr/bin/env python
"""
Test script for the image sync functionality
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
from products.image_sync_service import ImageSyncService

def test_image_sync():
    """Test the image sync functionality"""
    print("🧪 TESTING IMAGE SYNC FUNCTIONALITY")
    print("=" * 60)
    
    # Get products with Printify IDs
    products_with_printify = Product.objects.filter(
        printify_id__isnull=False
    ).exclude(printify_id='')
    
    print(f"Found {products_with_printify.count()} products with Printify IDs")
    
    if not products_with_printify.exists():
        print("❌ No products with Printify IDs found. Cannot test image sync.")
        return
    
    # Test with the first product
    test_product = products_with_printify.first()
    print(f"\n🎯 Testing with product: {test_product.name}")
    print(f"   Printify ID: {test_product.printify_id}")
    print(f"   Current images: {test_product.images.count()}")
    print(f"   Last image sync: {test_product.last_image_sync or 'Never'}")
    
    # Initialize the sync service
    sync_service = ImageSyncService()
    
    # Test single product sync
    print(f"\n🔄 Starting image sync for '{test_product.name}'...")
    result = sync_service.sync_product_images(test_product)
    
    # Display results
    print(f"\n📊 SYNC RESULTS:")
    print(f"   Success: {result['success']}")
    print(f"   Images added: {result['images_added']}")
    print(f"   Images updated: {result['images_updated']}")
    print(f"   Images removed: {result['images_removed']}")
    
    if result['messages']:
        print(f"   Messages: {'; '.join(result['messages'])}")
    
    if result['errors']:
        print(f"   Errors: {'; '.join(result['errors'])}")
    
    # Check the updated product
    test_product.refresh_from_db()
    print(f"\n📈 AFTER SYNC:")
    print(f"   Total images: {test_product.images.count()}")
    print(f"   Last image sync: {test_product.last_image_sync}")
    
    # Show image details
    if test_product.images.exists():
        print(f"\n🖼️ IMAGE DETAILS:")
        for i, image in enumerate(test_product.images.all()[:3], 1):
            print(f"   Image {i}: {image.alt_text}")
            print(f"     URL: {image.image_url[:80]}...")
            print(f"     Primary: {image.is_primary}")
    
    return result

def test_multiple_products():
    """Test syncing multiple products"""
    print(f"\n🔄 TESTING MULTIPLE PRODUCT SYNC")
    print("=" * 60)
    
    # Get first 2 products with Printify IDs
    products = Product.objects.filter(
        printify_id__isnull=False
    ).exclude(printify_id='')[:2]
    
    if products.count() < 2:
        print("❌ Need at least 2 products with Printify IDs for this test")
        return
    
    print(f"Testing with {products.count()} products:")
    for product in products:
        print(f"   - {product.name} (ID: {product.printify_id})")
    
    # Initialize the sync service
    sync_service = ImageSyncService()
    
    # Test multiple product sync
    print(f"\n🔄 Starting bulk image sync...")
    summary = sync_service.sync_multiple_products(products)
    
    # Display summary
    print(f"\n📊 BULK SYNC SUMMARY:")
    print(f"   Total products: {summary['total_products']}")
    print(f"   Successful syncs: {summary['successful_syncs']}")
    print(f"   Failed syncs: {summary['failed_syncs']}")
    print(f"   Total images added: {summary['total_images_added']}")
    print(f"   Total images updated: {summary['total_images_updated']}")
    
    if summary['errors']:
        print(f"   Errors: {'; '.join(summary['errors'][:2])}")
    
    return summary

def show_current_status():
    """Show current status of products and images"""
    print(f"\n📊 CURRENT STATUS")
    print("=" * 60)
    
    total_products = Product.objects.count()
    products_with_printify = Product.objects.filter(
        printify_id__isnull=False
    ).exclude(printify_id='').count()
    
    products_with_images = Product.objects.filter(images__isnull=False).distinct().count()
    total_images = ProductImage.objects.count()
    
    products_synced = Product.objects.filter(last_image_sync__isnull=False).count()
    
    print(f"📦 Products:")
    print(f"   Total: {total_products}")
    print(f"   With Printify ID: {products_with_printify}")
    print(f"   With images: {products_with_images}")
    print(f"   Previously synced: {products_synced}")
    
    print(f"\n🖼️ Images:")
    print(f"   Total: {total_images}")
    
    # Show recent syncs
    recent_syncs = Product.objects.filter(
        last_image_sync__isnull=False
    ).order_by('-last_image_sync')[:3]
    
    if recent_syncs.exists():
        print(f"\n🕒 Recent syncs:")
        for product in recent_syncs:
            print(f"   - {product.name}: {product.last_image_sync}")

def main():
    """Main test function"""
    print("🚀 IMAGE SYNC FUNCTIONALITY TEST")
    print("=" * 60)
    
    # Show current status
    show_current_status()
    
    # Test single product sync
    single_result = test_image_sync()
    
    # Test multiple product sync
    multiple_result = test_multiple_products()
    
    # Show final status
    show_current_status()
    
    # Final summary
    print(f"\n🎉 TEST COMPLETED")
    print("=" * 60)
    
    if single_result and single_result['success']:
        print("✅ Single product sync: PASSED")
    else:
        print("❌ Single product sync: FAILED")
    
    if multiple_result and multiple_result['successful_syncs'] > 0:
        print("✅ Multiple product sync: PASSED")
    else:
        print("❌ Multiple product sync: FAILED")
    
    print(f"\n📋 NEXT STEPS:")
    print("1. Test the admin interface:")
    print("   - Go to /admin/products/product/")
    print("   - Select products and use 'Sync images from Printify' action")
    print("   - Or edit a product and click 'Sync Images' button")
    print("2. Test the ProductImage admin:")
    print("   - Go to /admin/products/productimage/")
    print("   - Select images and use sync action")

if __name__ == '__main__':
    main()
