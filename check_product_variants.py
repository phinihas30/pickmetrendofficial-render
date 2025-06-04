#!/usr/bin/env python
"""
Check what variants exist for the product in the cart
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

from products.models import Product, ProductVariant
from orders.models import Cart, CartItem

def check_product_variants():
    """Check variants for the product in the cart"""
    print("🔍 CHECKING PRODUCT VARIANTS")
    print("=" * 60)
    
    # Get the cart item
    cart_item = CartItem.objects.first()
    if not cart_item:
        print("❌ No cart items found")
        return
    
    product = cart_item.product
    print(f"📦 Product: {product.name}")
    print(f"   Product ID: {product.id}")
    print(f"   Cart Item Variant ID: {cart_item.variant_id}")
    
    # Check ProductVariant records
    variants = ProductVariant.objects.filter(product=product)
    print(f"\n🎨 ProductVariant Records: {variants.count()}")
    
    if variants.count() == 0:
        print("❌ No ProductVariant records found for this product")
        
        # Check if product has variants_json
        if product.variants_json:
            print(f"\n📄 Product has variants_json with {len(product.variants_json)} variants")
            print("🔧 Need to create ProductVariant records from variants_json")
            
            # Show first few variants from JSON
            for i, variant in enumerate(product.variants_json[:5], 1):
                print(f"   {i}. {variant.get('title', 'No title')}")
                print(f"      ID: {variant.get('id', 'No ID')}")
                print(f"      Price: ₹{variant.get('price', 'No price')}")
                
                # Check if this matches our cart item
                if str(variant.get('id')) == str(cart_item.variant_id):
                    print(f"      ✅ MATCHES CART ITEM!")
        else:
            print("❌ Product has no variants_json either")
    else:
        print("✅ ProductVariant records found:")
        for i, variant in enumerate(variants[:10], 1):
            print(f"   {i}. {variant.title}")
            print(f"      Variant ID: {variant.variant_id}")
            print(f"      Color: {variant.color}")
            print(f"      Size: {variant.size}")
            print(f"      Price: ₹{variant.price}")
            
            # Check if this matches our cart item
            if str(variant.variant_id) == str(cart_item.variant_id):
                print(f"      ✅ MATCHES CART ITEM!")

def create_missing_variants():
    """Create ProductVariant records from variants_json if missing"""
    print(f"\n🔧 CREATING MISSING PRODUCT VARIANTS")
    print("=" * 60)
    
    cart_item = CartItem.objects.first()
    if not cart_item:
        return
    
    product = cart_item.product
    
    if not product.variants_json:
        print("❌ No variants_json to create from")
        return
    
    print(f"📦 Creating variants for: {product.name}")
    print(f"   Variants in JSON: {len(product.variants_json)}")
    
    created_count = 0
    
    for variant_data in product.variants_json:
        variant_id = str(variant_data.get('id', ''))
        title = variant_data.get('title', '')
        price = variant_data.get('price', 0)
        
        if not variant_id:
            continue
        
        # Check if variant already exists
        if ProductVariant.objects.filter(product=product, variant_id=variant_id).exists():
            continue
        
        # Extract color and size from title
        color = None
        size = None
        
        if ' / ' in title:
            parts = title.split(' / ')
            if len(parts) >= 2:
                color = parts[0].strip()
                size = parts[1].strip()
        
        # Create ProductVariant
        try:
            variant = ProductVariant.objects.create(
                product=product,
                variant_id=variant_id,
                title=title,
                color=color,
                size=size,
                price=price,
                is_available=True
            )
            created_count += 1
            
            # Check if this is the one in our cart
            if str(variant_id) == str(cart_item.variant_id):
                print(f"   ✅ Created CART VARIANT: {title}")
                print(f"      ID: {variant_id}")
                print(f"      Color: {color}")
                print(f"      Size: {size}")
                print(f"      Price: ₹{price}")
            
        except Exception as e:
            print(f"   ❌ Error creating variant {variant_id}: {str(e)}")
    
    print(f"\n✅ Created {created_count} ProductVariant records")
    
    # Test the cart item again
    print(f"\n🧪 TESTING CART ITEM AFTER CREATION:")
    cart_item.refresh_from_db()
    
    variant_details = cart_item.get_variant_details()
    variant_price = cart_item.get_variant_price()
    
    print(f"   Variant Details: {variant_details}")
    print(f"   Variant Price: ₹{variant_price}")
    
    if variant_details:
        print(f"   ✅ SUCCESS! Variant details now available")
    else:
        print(f"   ❌ Still no variant details")

def main():
    """Main function"""
    print("🚀 PRODUCT VARIANT ANALYSIS")
    print("=" * 60)
    
    check_product_variants()
    
    # Ask if we should create missing variants
    response = input(f"\nCreate missing ProductVariant records? (y/n): ").lower().strip()
    if response == 'y':
        create_missing_variants()

if __name__ == '__main__':
    main()
