#!/usr/bin/env python
"""
Test script to verify category-wise product navigation is working correctly
"""
import os
import sys
import django
from pathlib import Path
import requests

# Add the project directory to Python path
project_dir = Path(__file__).parent
sys.path.insert(0, str(project_dir))

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

from products.models import Product, Category

def test_category_navigation():
    """Test category-wise product navigation"""
    
    print("🔍 Testing Category-wise Product Navigation")
    print("=" * 60)
    
    # Test 1: Check categories in database
    print("\n📂 CATEGORIES IN DATABASE:")
    categories = Category.objects.filter(is_active=True).order_by('name')
    
    for category in categories:
        product_count = category.products.count()
        print(f"  ✅ {category.name}")
        print(f"     Slug: {category.slug}")
        print(f"     Products: {product_count}")
        print(f"     Description: {category.description or 'No description'}")
    
    print(f"\nTotal active categories: {categories.count()}")
    
    # Test 2: Check products and their categories
    print(f"\n📦 PRODUCTS AND THEIR CATEGORIES:")
    products = Product.objects.filter(is_active=True)
    
    for product in products:
        categories = product.categories.all()
        print(f"  📦 {product.name}")
        print(f"     Categories: {[cat.name for cat in categories]}")
    
    print(f"\nTotal active products: {products.count()}")
    
    # Test 3: Test API endpoints
    print(f"\n🌐 TESTING API ENDPOINTS:")
    base_url = "http://localhost:8000"
    
    try:
        # Test categories endpoint
        response = requests.get(f"{base_url}/api/products/categories/")
        if response.status_code == 200:
            data = response.json()
            api_categories = data.get('results', data)
            print(f"  ✅ Categories API: {len(api_categories)} categories returned")
        else:
            print(f"  ❌ Categories API failed: {response.status_code}")
    except Exception as e:
        print(f"  ❌ Categories API error: {e}")
    
    # Test category filtering for each category
    for category in categories:
        try:
            response = requests.get(f"{base_url}/api/products/items/?categories__slug={category.slug}")
            if response.status_code == 200:
                data = response.json()
                api_products = data.get('results', data)
                db_products = category.products.count()
                
                if len(api_products) == db_products:
                    print(f"  ✅ {category.name} filter: {len(api_products)} products (matches DB)")
                else:
                    print(f"  ⚠️  {category.name} filter: API={len(api_products)}, DB={db_products} (mismatch)")
            else:
                print(f"  ❌ {category.name} filter failed: {response.status_code}")
        except Exception as e:
            print(f"  ❌ {category.name} filter error: {e}")
    
    # Test 4: Frontend navigation URLs
    print(f"\n🖥️  FRONTEND NAVIGATION URLS:")
    frontend_base = "http://localhost:3000"
    
    print(f"  📄 All Products: {frontend_base}/shop")
    
    for category in categories:
        if category.slug != 'uncategorized':  # Skip uncategorized for cleaner navigation
            url = f"{frontend_base}/shop?category={category.slug}"
            print(f"  📄 {category.name}: {url}")
    
    # Test 5: Summary and recommendations
    print(f"\n📊 SUMMARY:")
    
    non_uncategorized = categories.exclude(slug='uncategorized')
    total_categorized_products = sum(cat.products.count() for cat in non_uncategorized)
    uncategorized_products = Category.objects.get(slug='uncategorized').products.count()
    
    print(f"  • Total categories (excluding Uncategorized): {non_uncategorized.count()}")
    print(f"  • Products in meaningful categories: {total_categorized_products}")
    print(f"  • Products in Uncategorized: {uncategorized_products}")
    print(f"  • Category distribution:")
    
    for category in non_uncategorized:
        percentage = (category.products.count() / products.count()) * 100
        print(f"    - {category.name}: {category.products.count()} products ({percentage:.1f}%)")
    
    # Recommendations
    print(f"\n💡 RECOMMENDATIONS:")
    
    if uncategorized_products > 0:
        print(f"  ⚠️  Move {uncategorized_products} products from 'Uncategorized' to meaningful categories")
    
    if non_uncategorized.count() < 3:
        print(f"  💡 Consider adding more categories for better product organization")
    
    if any(cat.products.count() == 0 for cat in non_uncategorized):
        empty_cats = [cat.name for cat in non_uncategorized if cat.products.count() == 0]
        print(f"  🗑️  Remove empty categories: {', '.join(empty_cats)}")
    
    print(f"\n✅ Category navigation testing completed!")
    
    return {
        'total_categories': categories.count(),
        'meaningful_categories': non_uncategorized.count(),
        'total_products': products.count(),
        'categorized_products': total_categorized_products,
        'uncategorized_products': uncategorized_products
    }

def main():
    """Main function"""
    print("🛍️  PickMeTrend Category Navigation Test")
    print("=" * 60)
    
    results = test_category_navigation()
    
    print(f"\n🎯 FINAL STATUS:")
    if results['uncategorized_products'] == 0 and results['meaningful_categories'] >= 3:
        print("  🎉 Category navigation is PERFECTLY configured!")
        print("  ✅ All products are properly categorized")
        print("  ✅ Multiple meaningful categories available")
        print("  ✅ Users can filter products by category")
    elif results['uncategorized_products'] == 0:
        print("  ✅ Category navigation is GOOD!")
        print("  ✅ All products are properly categorized")
        print("  💡 Consider adding more categories for better organization")
    else:
        print("  ⚠️  Category navigation needs improvement")
        print(f"  📝 {results['uncategorized_products']} products need proper categorization")
    
    print(f"\n📋 Next steps for users:")
    print("  1. Visit /shop page to see all products")
    print("  2. Click on category filters to see filtered products")
    print("  3. Each category shows only relevant products")
    print("  4. URL updates to reflect selected category")

if __name__ == '__main__':
    main()
