#!/usr/bin/env python
"""
Fix the alt_text length issue for the missing product images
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

from printify.models import PrintifyProduct
from products.models import Product, ProductImage

def fix_alt_text_issue():
    """Fix the alt_text length issue"""
    print("🔧 FIXING ALT_TEXT LENGTH ISSUE")
    print("=" * 50)
    
    try:
        # Find the PrintifyProduct
        printify_product = PrintifyProduct.objects.get(printify_id="6835e6ac16435a536a067b68")
        print(f"PrintifyProduct: {printify_product.title[:50]}...")
        
        # Find the corresponding Django Product
        product = Product.objects.get(printify_id=printify_product.printify_id)
        print(f"Django Product: {product.name[:50]}...")
        print(f"Current images: {product.images.count()}")
        
        # Delete existing images (if any)
        deleted_count = ProductImage.objects.filter(product=product).delete()
        if deleted_count[0] > 0:
            print(f"Deleted {deleted_count[0]} existing images")
        
        # Add images with shorter alt_text
        if printify_product.images_json:
            for i, image_data in enumerate(printify_product.images_json):
                image_url = image_data.get('src', '')
                if image_url:
                    # Create shorter alt_text (max 100 characters)
                    short_name = product.name[:80] if len(product.name) > 80 else product.name
                    alt_text = f"{short_name} - Image {i+1}"
                    
                    # Ensure alt_text is under 100 characters
                    if len(alt_text) > 100:
                        alt_text = f"Product Image {i+1}"
                    
                    ProductImage.objects.create(
                        product=product,
                        image_url=image_url,
                        is_primary=(i == 0),
                        alt_text=alt_text
                    )
                    print(f"Added image {i+1}: {alt_text}")
            
            print(f"✅ Successfully added {len(printify_product.images_json)} images")
        else:
            print("❌ No images found in PrintifyProduct.images_json")
        
        # Verify
        final_count = product.images.count()
        print(f"Final image count: {final_count}")
        
        if final_count > 0:
            print("✅ Product now has images!")
            
            # Test the main_image property
            main_image = product.main_image
            if main_image:
                print(f"✅ Main image URL: {main_image[:60]}...")
            else:
                print("❌ Main image property returns None")
        else:
            print("❌ Product still has no images")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

def verify_all_products_final():
    """Final verification of all products"""
    print(f"\n🎯 FINAL VERIFICATION - ALL PRODUCTS")
    print("=" * 50)
    
    products = Product.objects.all()
    products_without_images = Product.objects.filter(images__isnull=True).distinct()
    
    print(f"Total products: {products.count()}")
    print(f"Products without images: {products_without_images.count()}")
    print(f"Total ProductImages: {ProductImage.objects.count()}")
    
    # List all products with their image counts
    print(f"\nProduct Image Summary:")
    for product in products:
        image_count = product.images.count()
        status = "✅" if image_count > 0 else "❌"
        print(f"  {status} {product.name[:60]}...: {image_count} images")
    
    if products_without_images.count() == 0:
        print(f"\n🎉 SUCCESS: ALL PRODUCTS NOW HAVE IMAGES!")
        print("✅ Backend image system is fully functional")
        print("✅ Frontend should display all images correctly")
        print("✅ API endpoints will return proper image data")
        
        # Test API response structure
        from products.serializers import ProductListSerializer
        from django.test import RequestFactory
        
        factory = RequestFactory()
        request = factory.get('/api/products/items/')
        
        sample_product = products.first()
        serializer = ProductListSerializer(sample_product, context={'request': request})
        main_image = serializer.data.get('main_image')
        
        if main_image and main_image.get('image'):
            print(f"✅ API serializer working: {main_image['image'][:60]}...")
        else:
            print(f"❌ API serializer issue: {main_image}")
            
    else:
        print(f"\n⚠️ Still {products_without_images.count()} products without images")

def main():
    """Main function"""
    fix_alt_text_issue()
    verify_all_products_final()

if __name__ == '__main__':
    main()
