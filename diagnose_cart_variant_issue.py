#!/usr/bin/env python
"""
Comprehensive diagnosis of cart variant issue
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

import json
from django.contrib.auth.models import User
from orders.models import Cart, CartItem
from orders.serializers import CartSerializer
from products.models import Product, ProductVariant

def diagnose_cart_variant_issue():
    """Comprehensive diagnosis of cart variant issue"""
    print("🔍 COMPREHENSIVE CART VARIANT DIAGNOSIS")
    print("=" * 70)
    
    # Step 1: Check current user's cart
    print("📋 STEP 1: CHECKING CURRENT USER'S CART")
    print("-" * 50)
    
    try:
        user = User.objects.get(username='phinihas')
        print(f"👤 User: {user.username}")
    except User.DoesNotExist:
        print("❌ User 'phinihas' not found")
        return
    
    # Get user's cart
    cart = Cart.objects.filter(user=user).first()
    if not cart:
        print("❌ No cart found for user")
        return
    
    print(f"🛒 Cart ID: {cart.id}")
    print(f"   Created: {cart.created_at}")
    print(f"   Items: {cart.items.count()}")
    
    if cart.items.count() == 0:
        print("⚠️ Cart is empty - creating test cart item")
        create_test_cart_item(user)
        cart.refresh_from_db()
    
    # Step 2: Examine each cart item in detail
    print(f"\n📦 STEP 2: EXAMINING CART ITEMS IN DETAIL")
    print("-" * 50)
    
    for i, item in enumerate(cart.items.all(), 1):
        print(f"\n🔍 CART ITEM {i}: {item.id}")
        print(f"   Product: {item.product.name}")
        print(f"   Product ID: {item.product.id}")
        print(f"   Quantity: {item.quantity}")
        print(f"   Variant ID: '{item.variant_id}'")
        print(f"   Product Base Price: ₹{item.product.price}")
        
        # Step 3: Validate variant ID mapping
        print(f"\n🔗 STEP 3: VALIDATING VARIANT ID MAPPING")
        print("-" * 30)
        
        if item.variant_id:
            # Check if variant exists
            try:
                variant = ProductVariant.objects.get(
                    product=item.product,
                    variant_id=item.variant_id
                )
                print(f"   ✅ Variant Found in Database:")
                print(f"      DB ID: {variant.id}")
                print(f"      Variant ID: {variant.variant_id}")
                print(f"      Title: {variant.title}")
                print(f"      Color: {variant.color}")
                print(f"      Size: {variant.size}")
                print(f"      Price: ₹{variant.price}")
                print(f"      Available: {variant.is_available}")
                
            except ProductVariant.DoesNotExist:
                print(f"   ❌ Variant NOT FOUND for ID: '{item.variant_id}'")
                
                # Show available variants for this product
                available_variants = ProductVariant.objects.filter(product=item.product)[:5]
                print(f"   📋 Available variants for this product:")
                for v in available_variants:
                    print(f"      {v.variant_id}: {v.title} (₹{v.price})")
        else:
            print(f"   ⚠️ No variant ID set")
        
        # Step 4: Test model methods
        print(f"\n🔧 STEP 4: TESTING MODEL METHODS")
        print("-" * 30)
        
        variant_details = item.get_variant_details()
        variant_price = item.get_variant_price()
        total_price = item.total_price
        
        print(f"   get_variant_details(): {variant_details}")
        print(f"   get_variant_price(): ₹{variant_price}")
        print(f"   total_price: ₹{total_price}")
        
        if variant_details:
            print(f"   ✅ Model methods working")
        else:
            print(f"   ❌ Model methods returning None")
    
    # Step 5: Test API serialization
    print(f"\n📡 STEP 5: TESTING API SERIALIZATION")
    print("-" * 50)
    
    serializer = CartSerializer(cart)
    api_data = serializer.data
    
    print(f"🔍 Cart API Response:")
    print(f"   Cart ID: {api_data.get('id')}")
    print(f"   Total Price: ₹{api_data.get('total_price')}")
    print(f"   Total Items: {api_data.get('total_items')}")
    print(f"   Items Count: {len(api_data.get('items', []))}")
    
    # Examine each serialized item
    for i, item_data in enumerate(api_data.get('items', []), 1):
        print(f"\n📦 API ITEM {i}:")
        print(f"   Product Name: {item_data.get('product', {}).get('name')}")
        print(f"   Product Price: ₹{item_data.get('product', {}).get('price')}")
        print(f"   Quantity: {item_data.get('quantity')}")
        print(f"   Variant ID: '{item_data.get('variant_id')}'")
        print(f"   Variant Details: {item_data.get('variant_details')}")
        print(f"   Variant Price: ₹{item_data.get('variant_price')}")
        print(f"   Total Price: ₹{item_data.get('total_price')}")
        
        # Check if variant data is correct
        variant_details = item_data.get('variant_details')
        if variant_details:
            print(f"   ✅ API includes variant details:")
            print(f"      Title: {variant_details.get('title')}")
            print(f"      Color: {variant_details.get('color')}")
            print(f"      Size: {variant_details.get('size')}")
            print(f"      Price: ₹{variant_details.get('price')}")
        else:
            print(f"   ❌ API missing variant details")
    
    # Step 6: Show complete API response
    print(f"\n📄 STEP 6: COMPLETE API RESPONSE")
    print("-" * 50)
    print(json.dumps(api_data, indent=2, default=str))
    
    # Step 7: Diagnosis summary
    print(f"\n🎯 STEP 7: DIAGNOSIS SUMMARY")
    print("-" * 50)
    
    issues_found = []
    
    for item in cart.items.all():
        if item.variant_id:
            # Check if variant exists
            if not ProductVariant.objects.filter(
                product=item.product, 
                variant_id=item.variant_id
            ).exists():
                issues_found.append(f"Cart item {item.id} has invalid variant_id: '{item.variant_id}'")
            
            # Check if model methods work
            if not item.get_variant_details():
                issues_found.append(f"Cart item {item.id} get_variant_details() returns None")
    
    # Check API response
    for item_data in api_data.get('items', []):
        if item_data.get('variant_id') and not item_data.get('variant_details'):
            issues_found.append(f"API item missing variant_details despite having variant_id")
    
    if issues_found:
        print("❌ ISSUES FOUND:")
        for issue in issues_found:
            print(f"   • {issue}")
    else:
        print("✅ NO ISSUES FOUND - Cart variant functionality working correctly")
    
    return len(issues_found) == 0

def create_test_cart_item(user):
    """Create a test cart item with valid variant"""
    print(f"\n🧪 CREATING TEST CART ITEM")
    
    # Get a product with variants
    product = Product.objects.filter(variants__isnull=False).first()
    if not product:
        print("❌ No products with variants found")
        return
    
    variant = product.variants.first()
    if not variant:
        print("❌ No variants found")
        return
    
    # Create or get cart
    cart, created = Cart.objects.get_or_create(user=user)
    
    # Add item with variant
    cart_item = CartItem.objects.create(
        cart=cart,
        product=product,
        quantity=1,
        variant_id=variant.variant_id
    )
    
    print(f"✅ Created test cart item:")
    print(f"   Product: {product.name}")
    print(f"   Variant: {variant.title}")
    print(f"   Variant ID: {variant.variant_id}")

def main():
    """Main diagnosis function"""
    print("🚀 CART VARIANT ISSUE DIAGNOSIS")
    print("=" * 70)
    
    success = diagnose_cart_variant_issue()
    
    if success:
        print(f"\n🎉 DIAGNOSIS COMPLETE: NO ISSUES FOUND")
        print("✅ Cart variant functionality appears to be working correctly")
    else:
        print(f"\n⚠️ DIAGNOSIS COMPLETE: ISSUES FOUND")
        print("❌ Cart variant functionality has problems that need fixing")

if __name__ == '__main__':
    main()
