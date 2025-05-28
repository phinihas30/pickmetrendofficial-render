#!/usr/bin/env python
"""
Fix Printify API issues in deployment environment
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

from django.conf import settings
from printify.api_client import PrintifyAPIClient
from printify.models import PrintifyProduct
from products.models import Product, ProductImage

def verify_environment_variables():
    """Verify all required environment variables are set"""
    print("🔧 Verifying Environment Variables")
    print("=" * 50)
    
    required_vars = {
        'PRINTIFY_API_TOKEN': settings.PRINTIFY_API_TOKEN,
        'PRINTIFY_SHOP_ID': settings.PRINTIFY_SHOP_ID,
        'SECRET_KEY': settings.SECRET_KEY,
        'DEBUG': settings.DEBUG
    }
    
    all_good = True
    for var_name, var_value in required_vars.items():
        if var_value:
            print(f"✅ {var_name}: {'*' * 10 if 'TOKEN' in var_name or 'KEY' in var_name else var_value}")
        else:
            print(f"❌ {var_name}: Not set")
            all_good = False
    
    return all_good

def test_api_in_deployment():
    """Test API specifically for deployment environment"""
    print("\n🌐 Testing API in Deployment Environment")
    print("=" * 50)
    
    try:
        client = PrintifyAPIClient()
        
        # Test basic connectivity
        shops = client.get_shops()
        print(f"✅ API Connection: {len(shops)} shops found")
        
        # Test product fetching
        shop_id = settings.PRINTIFY_SHOP_ID
        products = client.get_products(shop_id)
        
        if isinstance(products, dict) and 'data' in products:
            products = products['data']
        
        print(f"✅ Products: {len(products)} products found")
        
        # Test image fetching for first product
        if products:
            first_product = products[0]
            product_id = first_product.get('id')
            detailed = client.get_product(shop_id, product_id)
            images = detailed.get('images', [])
            print(f"✅ Images: {len(images)} images for first product")
        
        return True, products
        
    except Exception as e:
        print(f"❌ API Test Failed: {str(e)}")
        return False, None

def sync_missing_printify_products():
    """Sync products to PrintifyProduct model"""
    print("\n📦 Syncing PrintifyProduct Records")
    print("=" * 50)
    
    try:
        client = PrintifyAPIClient()
        shop_id = settings.PRINTIFY_SHOP_ID
        
        # Get products from API
        products = client.get_products(shop_id)
        if isinstance(products, dict) and 'data' in products:
            products = products['data']
        
        synced = 0
        for product_data in products:
            product_id = str(product_data.get('id'))
            title = product_data.get('title', 'Unknown')
            
            # Get detailed product info
            detailed = client.get_product(shop_id, product_id)
            
            # Create or update PrintifyProduct
            printify_product, created = PrintifyProduct.objects.update_or_create(
                printify_id=product_id,
                defaults={
                    'title': title,
                    'description': detailed.get('description', ''),
                    'blueprint_id': str(detailed.get('blueprint_id', '')),
                    'print_provider_id': str(detailed.get('print_provider_id', '')),
                    'variants_json': detailed.get('variants', []),
                    'images_json': detailed.get('images', [])
                }
            )
            
            action = "Created" if created else "Updated"
            print(f"  {action}: {title}")
            synced += 1
        
        print(f"✅ Synced {synced} PrintifyProduct records")
        return True
        
    except Exception as e:
        print(f"❌ Sync Failed: {str(e)}")
        return False

def create_deployment_health_check():
    """Create a health check endpoint for deployment"""
    print("\n🏥 Creating Deployment Health Check")
    print("=" * 50)
    
    health_check_code = '''
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from printify.api_client import PrintifyAPIClient
from django.conf import settings
import json

@csrf_exempt
@require_http_methods(["GET"])
def printify_health_check(request):
    """Health check endpoint for Printify API"""
    try:
        client = PrintifyAPIClient()
        shops = client.get_shops()
        
        return JsonResponse({
            "status": "healthy",
            "printify_api": "connected",
            "shops_count": len(shops),
            "api_token_configured": bool(settings.PRINTIFY_API_TOKEN),
            "shop_id_configured": bool(settings.PRINTIFY_SHOP_ID)
        })
    except Exception as e:
        return JsonResponse({
            "status": "unhealthy",
            "error": str(e),
            "printify_api": "disconnected"
        }, status=500)
'''
    
    # Write health check view
    health_check_file = project_dir / 'printify' / 'health_check.py'
    with open(health_check_file, 'w') as f:
        f.write(health_check_code)
    
    print(f"✅ Health check created: {health_check_file}")
    print("Add this to your URLs:")
    print("path('api/health/printify/', include('printify.health_check.printify_health_check'))")

def main():
    """Main function"""
    print("🚀 Printify Deployment Fix Tool")
    print("=" * 50)
    
    # Step 1: Verify environment
    env_ok = verify_environment_variables()
    if not env_ok:
        print("\n❌ Environment variables missing. Set them in Render dashboard.")
        return
    
    # Step 2: Test API
    api_ok, products = test_api_in_deployment()
    if not api_ok:
        print("\n❌ API test failed. Check network connectivity and credentials.")
        return
    
    # Step 3: Sync PrintifyProduct records
    sync_ok = sync_missing_printify_products()
    
    # Step 4: Create health check
    create_deployment_health_check()
    
    print("\n" + "=" * 50)
    print("🎯 DEPLOYMENT FIX SUMMARY")
    print("=" * 50)
    print(f"Environment Variables: {'✅' if env_ok else '❌'}")
    print(f"API Connectivity: {'✅' if api_ok else '❌'}")
    print(f"PrintifyProduct Sync: {'✅' if sync_ok else '❌'}")
    
    if env_ok and api_ok:
        print("\n🎉 Printify API is working correctly!")
        print("\nIf you're still seeing issues:")
        print("1. Check frontend CORS settings")
        print("2. Verify frontend API endpoints")
        print("3. Check browser console for errors")
        print("4. Test the health check endpoint")
    else:
        print("\n⚠️ Issues found. Please fix the above problems.")

if __name__ == '__main__':
    main()
