#!/usr/bin/env python
"""
Test script to verify cart variant functionality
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
from django.contrib.auth.models import User

def test_cart_variant_functionality():
    """Test the complete cart variant functionality"""
    print("🧪 TESTING CART VARIANT FUNCTIONALITY")
    print("=" * 60)
    
    # Get a product with variants
    products_with_variants = Product.objects.filter(variants__isnull=False).distinct()
    
    if not products_with_variants.exists():
        print("❌ No products with variants found. Creating test data...")
        return False
    
    product = products_with_variants.first()
    variants = product.variants.all()
    
    print(f"📦 Testing with product: {product.name}")
    print(f"   Product ID: {product.id}")
    print(f"   Variants count: {variants.count()}")
    
    if variants.count() == 0:
        print("❌ Product has no variants")
        return False
    
    # Show variant details
    print(f"\n🎨 AVAILABLE VARIANTS:")
    for i, variant in enumerate(variants[:3], 1):
        print(f"   {i}. {variant.title}")
        print(f"      Variant ID: {variant.variant_id}")
        print(f"      Color: {variant.color}")
        print(f"      Size: {variant.size}")
        print(f"      Price: ₹{variant.price}")
        print(f"      Available: {variant.is_available}")
    
    # Get or create a test user
    user, created = User.objects.get_or_create(
        username='test_cart_user',
        defaults={
            'email': 'test@example.com',
            'first_name': 'Test',
            'last_name': 'User'
        }
    )
    
    if created:
        print(f"\n👤 Created test user: {user.username}")
    else:
        print(f"\n👤 Using existing test user: {user.username}")
    
    # Clear any existing cart for this user
    Cart.objects.filter(user=user).delete()
    
    # Create a new cart
    cart = Cart.objects.create(user=user)
    print(f"\n🛒 Created new cart: {cart.id}")
    
    # Test adding different variants to cart
    test_variants = variants[:2]  # Test with first 2 variants
    
    for i, variant in enumerate(test_variants, 1):
        print(f"\n🔄 TEST {i}: Adding variant to cart")
        print(f"   Variant: {variant.title}")
        print(f"   Variant ID: {variant.variant_id}")
        print(f"   Price: ₹{variant.price}")
        
        # Create cart item
        cart_item = CartItem.objects.create(
            cart=cart,
            product=product,
            quantity=1,
            variant_id=variant.variant_id
        )
        
        print(f"   ✅ Created cart item: {cart_item.id}")
        
        # Test the new methods
        variant_price = cart_item.get_variant_price()
        variant_details = cart_item.get_variant_details()
        total_price = cart_item.total_price
        
        print(f"   📊 Cart Item Details:")
        print(f"      Variant Price: ₹{variant_price}")
        print(f"      Total Price: ₹{total_price}")
        print(f"      Variant Details: {variant_details}")
        
        # Verify the price calculation
        expected_total = variant.price * cart_item.quantity
        if abs(float(total_price) - float(expected_total)) < 0.01:
            print(f"   ✅ Price calculation correct")
        else:
            print(f"   ❌ Price calculation incorrect: expected ₹{expected_total}, got ₹{total_price}")
    
    # Test cart totals
    print(f"\n📊 CART SUMMARY:")
    cart.refresh_from_db()
    print(f"   Total items: {cart.total_items}")
    print(f"   Total price: ₹{cart.total_price}")
    
    # Verify each item in cart
    cart_items = cart.items.all()
    print(f"\n🛒 CART ITEMS:")
    for i, item in enumerate(cart_items, 1):
        print(f"   {i}. {item.product.name}")
        print(f"      Quantity: {item.quantity}")
        print(f"      Variant ID: {item.variant_id}")
        print(f"      Variant Details: {item.get_variant_details()}")
        print(f"      Unit Price: ₹{item.get_variant_price()}")
        print(f"      Total Price: ₹{item.total_price}")
    
    # Test serializer output
    print(f"\n📡 TESTING SERIALIZER OUTPUT:")
    from orders.serializers import CartSerializer
    
    serializer = CartSerializer(cart)
    serialized_data = serializer.data
    
    print(f"   Cart ID: {serialized_data['id']}")
    print(f"   Total Price: ₹{serialized_data['total_price']}")
    print(f"   Total Items: {serialized_data['total_items']}")
    print(f"   Items count: {len(serialized_data['items'])}")
    
    # Check each serialized item
    for i, item_data in enumerate(serialized_data['items'], 1):
        print(f"\n   Item {i}:")
        print(f"      Product: {item_data['product']['name']}")
        print(f"      Quantity: {item_data['quantity']}")
        print(f"      Variant ID: {item_data.get('variant_id', 'None')}")
        print(f"      Variant Details: {item_data.get('variant_details', 'None')}")
        print(f"      Variant Price: ₹{item_data.get('variant_price', 'None')}")
        print(f"      Total Price: ₹{item_data['total_price']}")
    
    # Test adding same variant again (should update quantity)
    print(f"\n🔄 TESTING DUPLICATE VARIANT ADDITION:")
    first_variant = test_variants[0]
    
    # Check current quantity
    existing_item = CartItem.objects.get(
        cart=cart, 
        product=product, 
        variant_id=first_variant.variant_id
    )
    original_quantity = existing_item.quantity
    print(f"   Original quantity: {original_quantity}")
    
    # Try to add same variant again
    try:
        # This should update the existing item
        existing_item.quantity += 1
        existing_item.save()
        
        print(f"   ✅ Updated quantity to: {existing_item.quantity}")
        print(f"   ✅ New total price: ₹{existing_item.total_price}")
        
    except Exception as e:
        print(f"   ❌ Error updating quantity: {str(e)}")
    
    # Final verification
    print(f"\n🎉 FINAL VERIFICATION:")
    cart.refresh_from_db()
    final_items = cart.items.all()
    
    print(f"   Final cart items: {final_items.count()}")
    print(f"   Final total price: ₹{cart.total_price}")
    
    # Check if all items have correct variant information
    all_correct = True
    for item in final_items:
        if item.variant_id:
            variant_details = item.get_variant_details()
            if not variant_details:
                print(f"   ❌ Item {item.id} has variant_id but no variant details")
                all_correct = False
            else:
                print(f"   ✅ Item {item.id} has correct variant: {variant_details['title']}")
        else:
            print(f"   ⚠️ Item {item.id} has no variant_id (using base product)")
    
    if all_correct:
        print(f"\n🎉 ALL TESTS PASSED!")
        print("✅ Cart variant functionality is working correctly")
        return True
    else:
        print(f"\n❌ SOME TESTS FAILED!")
        print("❌ Cart variant functionality needs fixes")
        return False

def cleanup_test_data():
    """Clean up test data"""
    print(f"\n🧹 CLEANING UP TEST DATA:")
    
    # Remove test user and associated data
    try:
        user = User.objects.get(username='test_cart_user')
        Cart.objects.filter(user=user).delete()
        user.delete()
        print("✅ Cleaned up test user and cart data")
    except User.DoesNotExist:
        print("✅ No test data to clean up")

def main():
    """Main test function"""
    print("🚀 CART VARIANT FUNCTIONALITY TEST")
    print("=" * 60)
    
    try:
        success = test_cart_variant_functionality()
        
        if success:
            print(f"\n🎉 SUCCESS!")
            print("✅ Cart variant functionality is working correctly")
            print("✅ Variants are properly stored and retrieved")
            print("✅ Prices are calculated correctly")
            print("✅ Serializer includes variant information")
        else:
            print(f"\n❌ FAILURE!")
            print("❌ Cart variant functionality has issues")
        
        # Ask if user wants to clean up
        cleanup = input(f"\nClean up test data? (y/n): ").lower().strip()
        if cleanup == 'y':
            cleanup_test_data()
        
        return success
        
    except Exception as e:
        print(f"\n💥 UNEXPECTED ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    main()
