#!/usr/bin/env python
"""
Fix the missing product with slug too long error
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

def fix_missing_product():
    """Fix the missing product with slug too long error"""
    print("🔧 FIXING MISSING PRODUCT")
    print("=" * 40)
    
    try:
        # Find the missing product
        missing_printify = PrintifyProduct.objects.get(printify_id="6835e6ac16435a536a067b68")
        print(f"Missing product: {missing_printify.title}")
        
        # Check if Product already exists
        try:
            existing_product = Product.objects.get(printify_id=missing_printify.printify_id)
            print(f"✅ Product already exists: {existing_product.name}")
            return
        except Product.DoesNotExist:
            pass
        
        # Create the Product with a shorter slug
        product = Product.objects.create(
            name=missing_printify.title,
            slug="cozy-winter-snuggles-tee-067b68",  # Shorter slug
            description=missing_printify.description or "Cozy winter tee from Printify",
            price=25.00,
            stock=100,
            printify_id=missing_printify.printify_id
        )
        
        print(f"✅ Created product: {product.name}")
        print(f"Slug: {product.slug}")
        
        # Add images
        images_json = missing_printify.images_json
        for i, image_data in enumerate(images_json):
            image_url = image_data.get('src', '')
            if image_url:
                ProductImage.objects.create(
                    product=product,
                    image_url=image_url,
                    is_primary=(i == 0),
                    alt_text=f"{product.name} - Image {i+1}"
                )
        
        print(f"✅ Added {len(images_json)} images")
        print(f"Product images count: {product.images.count()}")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")

def verify_all_products():
    """Verify all products have images"""
    print(f"\n✅ VERIFYING ALL PRODUCTS")
    print("=" * 40)
    
    products = Product.objects.all()
    print(f"Total products: {products.count()}")
    
    products_without_images = 0
    for product in products:
        image_count = product.images.count()
        if image_count == 0:
            print(f"❌ {product.name}: No images")
            products_without_images += 1
        else:
            print(f"✅ {product.name}: {image_count} images")
    
    print(f"\nSummary:")
    print(f"  Products with images: {products.count() - products_without_images}")
    print(f"  Products without images: {products_without_images}")
    
    if products_without_images == 0:
        print(f"🎉 ALL PRODUCTS HAVE IMAGES!")
    
    # Check total image count
    total_images = ProductImage.objects.count()
    print(f"  Total ProductImages: {total_images}")

def main():
    """Main function"""
    fix_missing_product()
    verify_all_products()

if __name__ == '__main__':
    main()
