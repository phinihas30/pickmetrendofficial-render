from django.http import JsonResponse
from django.db import connection
from django.views.decorators.csrf import csrf_exempt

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
