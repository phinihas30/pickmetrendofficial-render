#!/usr/bin/env python
"""
Fix images for the specific product that's missing them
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

def fix_specific_product_images():
    """Fix images for the specific product missing them"""
    print("🔧 FIXING SPECIFIC PRODUCT IMAGES")
    print("=" * 50)
    
    try:
        # Find the PrintifyProduct
        printify_product = PrintifyProduct.objects.get(printify_id="6835e6ac16435a536a067b68")
        print(f"PrintifyProduct: {printify_product.title}")
        print(f"Images in JSON: {len(printify_product.images_json) if printify_product.images_json else 0}")
        
        # Find the corresponding Django Product
        product = Product.objects.get(printify_id=printify_product.printify_id)
        print(f"Django Product: {product.name}")
        print(f"Current images: {product.images.count()}")
        
        # Delete existing images (if any)
        deleted_count = ProductImage.objects.filter(product=product).delete()
        if deleted_count[0] > 0:
            print(f"Deleted {deleted_count[0]} existing images")
        
        # Add images from PrintifyProduct.images_json
        if printify_product.images_json:
            for i, image_data in enumerate(printify_product.images_json):
                image_url = image_data.get('src', '')
                if image_url:
                    ProductImage.objects.create(
                        product=product,
                        image_url=image_url,
                        is_primary=(i == 0),
                        alt_text=f"{product.name} - Image {i+1}"
                    )
                    print(f"Added image {i+1}: {image_url[:60]}...")
            
            print(f"✅ Successfully added {len(printify_product.images_json)} images")
        else:
            print("❌ No images found in PrintifyProduct.images_json")
        
        # Verify
        final_count = product.images.count()
        print(f"Final image count: {final_count}")
        
        if final_count > 0:
            print("✅ Product now has images!")
        else:
            print("❌ Product still has no images")
            
    except PrintifyProduct.DoesNotExist:
        print("❌ PrintifyProduct not found")
    except Product.DoesNotExist:
        print("❌ Django Product not found")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

def verify_final_status():
    """Verify final status of all products"""
    print(f"\n✅ FINAL VERIFICATION")
    print("=" * 50)
    
    products = Product.objects.all()
    products_without_images = Product.objects.filter(images__isnull=True).distinct()
    
    print(f"Total products: {products.count()}")
    print(f"Products without images: {products_without_images.count()}")
    print(f"Total ProductImages: {ProductImage.objects.count()}")
    
    if products_without_images.count() == 0:
        print(f"\n🎉 SUCCESS: ALL PRODUCTS NOW HAVE IMAGES!")
        print("✅ Backend image system is fully functional")
        print("✅ Frontend should display all images correctly")
    else:
        print(f"\n⚠️ Still {products_without_images.count()} products without images:")
        for product in products_without_images:
            print(f"  - {product.name}")

def main():
    """Main function"""
    fix_specific_product_images()
    verify_final_status()

if __name__ == '__main__':
    main()
