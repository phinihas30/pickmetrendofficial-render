import os
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

from products.models import Product

def delete_non_printify_products():
    # Get counts before deletion
    total_before = Product.objects.count()
    printify_before = Product.objects.exclude(printify_id__isnull=True).exclude(printify_id='').count()
    non_printify_before = total_before - printify_before
    
    print(f"Before deletion:")
    print(f"Total products: {total_before}")
    print(f"Printify products: {printify_before}")
    print(f"Non-Printify products: {non_printify_before}")
    
    # Delete products without printify_id
    deleted_null = Product.objects.filter(printify_id__isnull=True).delete()
    deleted_empty = Product.objects.filter(printify_id='').delete()
    
    # Get counts after deletion
    total_after = Product.objects.count()
    printify_after = Product.objects.exclude(printify_id__isnull=True).exclude(printify_id='').count()
    non_printify_after = total_after - printify_after
    
    print(f"\nAfter deletion:")
    print(f"Total products: {total_after}")
    print(f"Printify products: {printify_after}")
    print(f"Non-Printify products: {non_printify_after}")
    print(f"\nDeleted {total_before - total_after} products")
    
    # List remaining products
    print("\nRemaining products:")
    for product in Product.objects.all():
        print(f"- {product.name} (ID: {product.id}, Printify ID: {product.printify_id})")

if __name__ == "__main__":
    delete_non_printify_products()
