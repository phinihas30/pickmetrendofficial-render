import os
import django
import json

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

from printify.models import PrintifyProduct
from products.models import Product, ProductImage

def fix_printify_images():
    # Get all Printify products
    printify_products = PrintifyProduct.objects.all()
    print(f"Found {printify_products.count()} Printify products")
    
    for printify_product in printify_products:
        print(f"\nProcessing Printify product: {printify_product.title} (ID: {printify_product.printify_id})")
        
        # Find corresponding Django product
        try:
            product = Product.objects.get(printify_id=printify_product.printify_id)
            print(f"Found corresponding Django product: {product.name} (ID: {product.id})")
            
            # Get images from Printify product
            images = printify_product.images_json
            if not images:
                print("No images found in Printify product")
                continue
                
            print(f"Found {len(images)} images in Printify product")
            
            # Delete existing product images
            deleted_count = ProductImage.objects.filter(product=product).delete()
            print(f"Deleted {deleted_count[0]} existing product images")
            
            # Create new product images
            for i, image_data in enumerate(images):
                image_url = image_data.get('src', '')
                if image_url:
                    ProductImage.objects.create(
                        product=product,
                        image=image_url,
                        image_url=image_url,
                        is_primary=(i == 0),
                        alt_text=f"{product.name} - Image {i+1}"
                    )
                    print(f"Created image {i+1}: {image_url}")
                else:
                    print(f"Skipped image {i+1}: No URL found")
            
            print(f"Successfully updated images for {product.name}")
            
        except Product.DoesNotExist:
            print(f"No Django product found with Printify ID: {printify_product.printify_id}")
            print("Creating new product from Printify data...")
            
            # Create new product from Printify data
            from django.utils.text import slugify
            import decimal
            
            # Get the first variant for pricing
            variants = printify_product.variants_json
            price = decimal.Decimal('0.00')
            if variants and len(variants) > 0:
                variant = variants[0]
                price_str = variant.get('price', '0')
                try:
                    price = decimal.Decimal(price_str)
                except (decimal.InvalidOperation, TypeError):
                    price = decimal.Decimal('0.00')
            
            # Create the product
            slug = slugify(printify_product.title)
            product = Product.objects.create(
                name=printify_product.title,
                slug=slug,
                description=printify_product.description or '',
                price=price,
                stock=100,  # Default stock
                printify_id=printify_product.printify_id,
                is_active=True
            )
            print(f"Created new product: {product.name} (ID: {product.id})")
            
            # Create product images
            images = printify_product.images_json
            if images:
                for i, image_data in enumerate(images):
                    image_url = image_data.get('src', '')
                    if image_url:
                        ProductImage.objects.create(
                            product=product,
                            image=image_url,
                            image_url=image_url,
                            is_primary=(i == 0),
                            alt_text=f"{product.name} - Image {i+1}"
                        )
                        print(f"Created image {i+1}: {image_url}")
                    else:
                        print(f"Skipped image {i+1}: No URL found")
            
            print(f"Successfully created product and images for {printify_product.title}")
    
    # Print summary
    print("\nSummary:")
    print(f"Total Printify products: {printify_products.count()}")
    print(f"Total Django products: {Product.objects.count()}")
    print(f"Total product images: {ProductImage.objects.count()}")

if __name__ == "__main__":
    fix_printify_images()
