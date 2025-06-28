"""
Token Purchase Views
===================

Views for handling token purchases via Razorpay
"""

import razorpay
import hmac
import hashlib
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .models import TokenPackage, TokenPurchase, Wallet

# Initialize Razorpay client
razorpay_client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_token_packages(request):
    """Get available token packages"""
    try:
        packages = TokenPackage.objects.filter(is_active=True)
        
        packages_data = []
        for package in packages:
            packages_data.append({
                'id': str(package.id),
                'name': package.name,
                'tokens': package.tokens,
                'price': float(package.price),
                'bonus_tokens': package.bonus_tokens,
                'popular': package.is_popular,
                'description': package.description,
            })
        
        return Response({
            'success': True,
            'packages': packages_data
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'packages': [],
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def initiate_purchase(request):
    """Initiate token purchase with Razorpay"""
    try:
        package_id = request.data.get('package_id')
        
        if not package_id:
            return Response({
                'success': False,
                'error': 'Package ID is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get the token package
        try:
            package = TokenPackage.objects.get(id=package_id, is_active=True)
        except TokenPackage.DoesNotExist:
            return Response({
                'success': False,
                'error': 'Invalid package selected'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Create Razorpay order
        amount = int(package.price * 100)  # Convert to paise

        # Generate short receipt ID (max 40 chars for Razorpay)
        # Format: tkn_12345678_abcd1234_efgh5678 (39 chars max)
        import time
        import hashlib
        timestamp = str(int(time.time()))[-8:]  # Last 8 digits of timestamp
        user_hash = hashlib.md5(str(request.user.id).encode()).hexdigest()[:8]  # First 8 chars of user ID hash
        package_hash = str(package.id).replace('-', '')[:8]  # First 8 chars of package ID without dashes
        receipt_id = f'tkn_{timestamp}_{user_hash}_{package_hash}'

        # Ensure receipt is under 40 characters (Razorpay limit)
        if len(receipt_id) > 40:
            receipt_id = receipt_id[:40]

        order_data = {
            'amount': amount,
            'currency': 'INR',
            'receipt': receipt_id,
            'notes': {
                'user_id': request.user.id,
                'package_id': str(package.id),
                'tokens': package.tokens,
                'bonus_tokens': package.bonus_tokens
            }
        }
        
        razorpay_order = razorpay_client.order.create(order_data)
        
        # Create purchase record
        purchase = TokenPurchase.objects.create(
            user=request.user,
            package=package,
            razorpay_order_id=razorpay_order['id'],
            amount_paid=package.price,
            tokens_purchased=package.tokens,
            bonus_tokens=package.bonus_tokens,
            payment_status='pending'
        )
        
        return Response({
            'success': True,
            'order_id': razorpay_order['id'],
            'amount': amount,
            'currency': 'INR',
            'razorpay_key': settings.RAZORPAY_KEY_ID,
            'user_details': {
                'name': request.user.get_full_name() or request.user.username,
                'email': request.user.email,
                'phone': getattr(request.user, 'phone', '')
            },
            'package_details': {
                'id': str(package.id),
                'name': package.name,
                'tokens': package.tokens,
                'price': float(package.price),
                'bonus_tokens': package.bonus_tokens,
                'description': package.description
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def complete_purchase(request):
    """Complete token purchase after Razorpay payment"""
    try:
        order_id = request.data.get('order_id')
        payment_id = request.data.get('payment_id')
        signature = request.data.get('signature')
        
        if not all([order_id, payment_id, signature]):
            return Response({
                'success': False,
                'error': 'Missing payment details'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get the purchase record
        try:
            purchase = TokenPurchase.objects.get(
                razorpay_order_id=order_id,
                user=request.user,
                payment_status='pending'
            )
        except TokenPurchase.DoesNotExist:
            return Response({
                'success': False,
                'error': 'Purchase record not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Verify Razorpay signature
        generated_signature = hmac.new(
            settings.RAZORPAY_KEY_SECRET.encode(),
            f"{order_id}|{payment_id}".encode(),
            hashlib.sha256
        ).hexdigest()
        
        if generated_signature != signature:
            purchase.payment_status = 'failed'
            purchase.save()
            return Response({
                'success': False,
                'error': 'Payment verification failed'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Payment verified, add tokens to wallet
        try:
            wallet = Wallet.objects.get(user=request.user)
        except Wallet.DoesNotExist:
            # Create wallet if it doesn't exist
            wallet = Wallet.objects.create(user=request.user)

        total_tokens = purchase.tokens_purchased + purchase.bonus_tokens

        # Create wallet transaction
        transaction = wallet.add_tokens(
            amount=total_tokens,
            transaction_type='token_purchase',
            description=f"Purchased {purchase.package.name} - {purchase.tokens_purchased} tokens"
            + (f" + {purchase.bonus_tokens} bonus" if purchase.bonus_tokens > 0 else "")
        )

        # Ensure transaction was created
        if not transaction:
            return Response({
                'success': False,
                'error': 'Failed to create wallet transaction'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        # Update purchase record
        purchase.razorpay_payment_id = payment_id
        purchase.razorpay_signature = signature
        purchase.payment_status = 'completed'
        purchase.completed_at = timezone.now()
        purchase.wallet_transaction = transaction
        purchase.save()
        
        return Response({
            'success': True,
            'tokens_added': total_tokens,
            'new_balance': wallet.balance,
            'transaction_id': str(transaction.id),
            'order_id': order_id,
            'payment_id': payment_id,
            'amount_paid': float(purchase.amount_paid),
            'package_name': purchase.package.name
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def purchase_history(request):
    """Get user's token purchase history"""
    try:
        purchases = TokenPurchase.objects.filter(user=request.user)
        
        purchases_data = []
        total_spent = 0
        total_tokens_bought = 0
        
        for purchase in purchases:
            purchases_data.append({
                'id': str(purchase.id),
                'package_name': purchase.package.name,
                'tokens_purchased': purchase.total_tokens,
                'amount_paid': float(purchase.amount_paid),
                'payment_status': purchase.payment_status,
                'created_at': purchase.created_at.isoformat(),
                'razorpay_payment_id': purchase.razorpay_payment_id
            })
            
            if purchase.payment_status == 'completed':
                total_spent += float(purchase.amount_paid)
                total_tokens_bought += purchase.total_tokens
        
        return Response({
            'success': True,
            'purchases': purchases_data,
            'total_spent': total_spent,
            'total_tokens_bought': total_tokens_bought
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'purchases': [],
            'total_spent': 0,
            'total_tokens_bought': 0,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def verify_payment(request, payment_id):
    """Verify payment status with Razorpay"""
    try:
        payment = razorpay_client.payment.fetch(payment_id)
        
        return Response({
            'success': True,
            'status': payment['status']
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'status': 'unknown',
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def debug_token_packages(request):
    """Debug endpoint to check token packages and database state"""
    try:
        from django.db import connection

        debug_info = {
            'database_connection': 'OK',
            'tables_exist': {},
            'model_access': {},
            'packages': []
        }

        # Check database connection and tables
        with connection.cursor() as cursor:
            # Check if tables exist
            for table_name in ['wallet_tokenpackage', 'wallet_tokenpurchase']:
                cursor.execute("""
                    SELECT EXISTS (
                        SELECT FROM information_schema.tables
                        WHERE table_schema = 'public'
                        AND table_name = %s
                    );
                """, [table_name])
                debug_info['tables_exist'][table_name] = cursor.fetchone()[0]

        # Try to access TokenPackage model
        try:
            from .models import TokenPackage
            debug_info['model_access']['TokenPackage'] = 'OK'

            # Try to query packages
            packages = TokenPackage.objects.all()
            debug_info['model_access']['TokenPackage_query'] = 'OK'
            debug_info['package_count'] = packages.count()

            for package in packages:
                debug_info['packages'].append({
                    'id': str(package.id),
                    'name': package.name,
                    'tokens': package.tokens,
                    'price': float(package.price),
                    'is_active': package.is_active
                })

        except Exception as e:
            debug_info['model_access']['TokenPackage'] = f'ERROR: {str(e)}'

        # Try to access TokenPurchase model
        try:
            from .models import TokenPurchase
            debug_info['model_access']['TokenPurchase'] = 'OK'

            purchases = TokenPurchase.objects.all()
            debug_info['model_access']['TokenPurchase_query'] = 'OK'
            debug_info['purchase_count'] = purchases.count()

        except Exception as e:
            debug_info['model_access']['TokenPurchase'] = f'ERROR: {str(e)}'

        return Response({
            'success': True,
            'debug_info': debug_info
        })

    except Exception as e:
        return Response({
            'success': False,
            'error': str(e),
            'error_type': type(e).__name__
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
