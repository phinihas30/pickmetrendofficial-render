import os
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

from products.models import Category, Product

def update_categories():
    # Update existing categories
    try:
        # Update Electronics to Custom T-Shirts
        custom_tshirts = Category.objects.get(id=1)
        custom_tshirts.name = "Custom T-Shirts"
        custom_tshirts.slug = "custom-tshirts"
        custom_tshirts.description = "Personalized and custom-designed t-shirts for all occasions"
        custom_tshirts.save()
        print(f"Updated category: {custom_tshirts.name}")
        
        # Update Home & Kitchen to Trendy Designs
        trendy = Category.objects.get(id=2)
        trendy.name = "Trendy Designs"
        trendy.slug = "trendy-designs"
        trendy.description = "Latest and most popular t-shirt designs and patterns"
        trendy.save()
        print(f"Updated category: {trendy.name}")
        
        # Update Fashion to Fashion Apparel
        fashion = Category.objects.get(id=3)
        fashion.name = "Fashion Apparel"
        fashion.slug = "fashion-apparel"
        fashion.description = "Stylish and fashionable clothing items and accessories"
        fashion.save()
        print(f"Updated category: {fashion.name}")
        
        print("All categories updated successfully!")
        
        # Update product categories if needed
        # This ensures products are properly categorized
        for product in Product.objects.all():
            # You can add logic here to reassign products to appropriate categories
            # For now, we'll just print the products
            print(f"Product: {product.name} - Category: {product.category.name}")
            
    except Category.DoesNotExist as e:
        print(f"Error: {e}")
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    update_categories()
