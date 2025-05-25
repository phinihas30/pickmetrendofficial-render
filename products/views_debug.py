from django.http import JsonResponse
from django.db import connection
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
import requests

@csrf_exempt
def debug_printify_api(request):
    """Debug view to test Printify API integration"""
    try:
        result = {
            'status': 'success',
            'checks': []
        }

        # Check 1: Environment Variables
        api_token = getattr(settings, 'PRINTIFY_API_TOKEN', None)
        shop_id = getattr(settings, 'PRINTIFY_SHOP_ID', None)

        result['checks'].append({
            'test': 'Environment Variables',
            'status': 'success' if api_token and shop_id else 'error',
            'message': f'API Token: {"✓ Set" if api_token else "✗ Missing"}, Shop ID: {shop_id if shop_id else "✗ Missing"}',
            'api_token_length': len(api_token) if api_token else 0,
            'shop_id': shop_id
        })

        if not api_token or not shop_id:
            return JsonResponse(result)

        # Check 2: API Authentication Test
        try:
            headers = {
                'Authorization': f'Bearer {api_token}',
                'Content-Type': 'application/json'
            }

            # Test basic API connectivity
            auth_response = requests.get(
                'https://api.printify.com/v1/shops.json',
                headers=headers,
                timeout=10
            )

            if auth_response.status_code == 200:
                shops_data = auth_response.json()
                result['checks'].append({
                    'test': 'API Authentication',
                    'status': 'success',
                    'message': f'Successfully authenticated. Found {len(shops_data)} shops.',
                    'shops': shops_data
                })
            else:
                result['checks'].append({
                    'test': 'API Authentication',
                    'status': 'error',
                    'message': f'Authentication failed. Status: {auth_response.status_code}',
                    'response': auth_response.text[:500]
                })

        except Exception as e:
            result['checks'].append({
                'test': 'API Authentication',
                'status': 'error',
                'message': f'API request failed: {str(e)}'
            })

        # Check 3: Shop-specific API Test
        try:
            products_response = requests.get(
                f'https://api.printify.com/v1/shops/{shop_id}/products.json',
                headers=headers,
                timeout=15
            )

            if products_response.status_code == 200:
                products_data = products_response.json()
                product_count = len(products_data.get('data', []))
                result['checks'].append({
                    'test': 'Products API',
                    'status': 'success',
                    'message': f'Successfully retrieved {product_count} products from shop {shop_id}',
                    'product_count': product_count,
                    'first_product': products_data.get('data', [{}])[0] if product_count > 0 else None
                })
            else:
                result['checks'].append({
                    'test': 'Products API',
                    'status': 'error',
                    'message': f'Failed to get products. Status: {products_response.status_code}',
                    'response': products_response.text[:500]
                })

        except Exception as e:
            result['checks'].append({
                'test': 'Products API',
                'status': 'error',
                'message': f'Products API request failed: {str(e)}'
            })

        # Check 4: Database Connection for Sync
        try:
            from products.models import Product, ProductImage

            existing_products = Product.objects.filter(printify_id__isnull=False).count()
            existing_images = ProductImage.objects.count()

            result['checks'].append({
                'test': 'Database Readiness',
                'status': 'success',
                'message': f'Database ready. Existing products with Printify ID: {existing_products}, Images: {existing_images}',
                'existing_products': existing_products,
                'existing_images': existing_images
            })

        except Exception as e:
            result['checks'].append({
                'test': 'Database Readiness',
                'status': 'error',
                'message': f'Database check failed: {str(e)}'
            })

        return JsonResponse(result)

    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'Critical error: {str(e)}',
            'checks': []
        })

@csrf_exempt
def test_sync_products(request):
    """Test endpoint to sync products without admin authentication"""
    try:
        from products.admin import ProductAdmin
        from products.models import Product, ProductImage, ProductVariant
        from django.contrib.admin.sites import site

        # Get current state before sync
        before_products = Product.objects.count()
        before_printify_products = Product.objects.filter(printify_id__isnull=False).count()
        before_images = ProductImage.objects.count()
        before_variants = ProductVariant.objects.count()

        # Create a ProductAdmin instance
        product_admin = ProductAdmin(Product, site)

        # Test the sync functionality
        try:
            synced_count = product_admin.sync_products_from_printify()

            # Get state after sync
            after_products = Product.objects.count()
            after_printify_products = Product.objects.filter(printify_id__isnull=False).count()
            after_images = ProductImage.objects.count()
            after_variants = ProductVariant.objects.count()

            return JsonResponse({
                'status': 'success',
                'message': f'Successfully synced {synced_count} products from Printify',
                'synced_count': synced_count,
                'before_sync': {
                    'total_products': before_products,
                    'printify_products': before_printify_products,
                    'images': before_images,
                    'variants': before_variants
                },
                'after_sync': {
                    'total_products': after_products,
                    'printify_products': after_printify_products,
                    'images': after_images,
                    'variants': after_variants
                },
                'changes': {
                    'products_added': after_products - before_products,
                    'images_added': after_images - before_images,
                    'variants_added': after_variants - before_variants
                }
            })

        except Exception as sync_error:
            import traceback
            return JsonResponse({
                'status': 'error',
                'message': f'Sync failed: {str(sync_error)}',
                'error_type': type(sync_error).__name__,
                'traceback': traceback.format_exc()
            })

    except Exception as e:
        import traceback
        return JsonResponse({
            'status': 'error',
            'message': f'Critical error: {str(e)}',
            'error_type': type(e).__name__,
            'traceback': traceback.format_exc()
        })

@csrf_exempt
def debug_productimage(request):
    """Debug view to check ProductImage model status"""
    try:
        from products.models import ProductImage, Product

        result = {
            'status': 'success',
            'checks': []
        }

        # Check 1: Can we import the model?
        try:
            result['checks'].append({
                'test': 'Model Import',
                'status': 'success',
                'message': 'ProductImage model imported successfully'
            })
        except Exception as e:
            result['checks'].append({
                'test': 'Model Import',
                'status': 'error',
                'message': f'Failed to import ProductImage: {str(e)}'
            })
            return JsonResponse(result)

        # Check 2: Can we query the model?
        try:
            count = ProductImage.objects.count()
            result['checks'].append({
                'test': 'Model Query',
                'status': 'success',
                'message': f'Found {count} ProductImage records'
            })
        except Exception as e:
            result['checks'].append({
                'test': 'Model Query',
                'status': 'error',
                'message': f'Failed to query ProductImage: {str(e)}'
            })

        # Check 3: Can we access image_url field?
        try:
            test_query = ProductImage.objects.filter(image_url__isnull=False)[:1]
            list(test_query)  # Force evaluation
            result['checks'].append({
                'test': 'image_url Field',
                'status': 'success',
                'message': 'image_url field is accessible'
            })
        except Exception as e:
            result['checks'].append({
                'test': 'image_url Field',
                'status': 'error',
                'message': f'image_url field error: {str(e)}'
            })

        # Check 4: Database table structure
        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT column_name, data_type, is_nullable
                    FROM information_schema.columns
                    WHERE table_name='products_productimage'
                    ORDER BY ordinal_position;
                """)
                columns = cursor.fetchall()

                result['checks'].append({
                    'test': 'Table Structure',
                    'status': 'success',
                    'message': f'Table has {len(columns)} columns',
                    'columns': [{'name': col[0], 'type': col[1], 'nullable': col[2]} for col in columns]
                })
        except Exception as e:
            result['checks'].append({
                'test': 'Table Structure',
                'status': 'error',
                'message': f'Failed to check table structure: {str(e)}'
            })

        # Check 5: Can we create a ProductImage?
        try:
            # Get or create a test product
            test_product, created = Product.objects.get_or_create(
                name='Debug Test Product',
                defaults={
                    'slug': 'debug-test-product',
                    'description': 'Debug test',
                    'price': 1.00,
                    'stock': 1
                }
            )

            # Try to create a test image
            test_image = ProductImage(
                product=test_product,
                image_url='https://example.com/debug.jpg',
                alt_text='Debug test image',
                is_primary=False
            )
            test_image.save()

            result['checks'].append({
                'test': 'Create ProductImage',
                'status': 'success',
                'message': f'Successfully created ProductImage with ID {test_image.id}'
            })

            # Clean up
            test_image.delete()
            if created:
                test_product.delete()

        except Exception as e:
            result['checks'].append({
                'test': 'Create ProductImage',
                'status': 'error',
                'message': f'Failed to create ProductImage: {str(e)}'
            })

        return JsonResponse(result)

    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'Critical error: {str(e)}',
            'checks': []
        })
