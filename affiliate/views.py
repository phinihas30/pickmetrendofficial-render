from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from django.db import transaction
from .models import AffiliateProduct, AffiliateClick
from .serializers import AffiliateProductSerializer, AffiliateClickSerializer


class AffiliateProductListView(generics.ListAPIView):
    """
    API endpoint to get all active affiliate products
    """
    serializer_class = AffiliateProductSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = None  # Disable pagination for this view

    def get_queryset(self):
        queryset = AffiliateProduct.objects.filter(is_active=True)
        print(f"🔍 Affiliate API called by user: {self.request.user}")
        print(f"📦 Found {queryset.count()} active affiliate products")
        return queryset

    def list(self, request, *args, **kwargs):
        print(f"🌐 Affiliate products API request from: {request.META.get('HTTP_ORIGIN', 'Unknown origin')}")
        print(f"🔑 Authorization header: {request.META.get('HTTP_AUTHORIZATION', 'No auth header')[:50]}...")
        response = super().list(request, *args, **kwargs)
        print(f"✅ Returning {len(response.data)} products")
        return response


class AffiliateClickCreateView(generics.CreateAPIView):
    """
    API endpoint to log affiliate clicks and reward tokens
    """
    serializer_class = AffiliateClickSerializer
    permission_classes = [permissions.IsAuthenticated]

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        """
        Create affiliate click with atomic transaction to ensure data consistency
        """
        try:
            response = super().create(request, *args, **kwargs)

            # Get the created click data
            click_data = response.data

            # Add success message with token reward info
            return Response({
                'success': True,
                'message': f'You earned {click_data["tokens_rewarded"]} PickMeTrend token(s) for checking out this product!',
                'tokens_rewarded': click_data['tokens_rewarded'],
                'click_id': click_data['id']
            }, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def affiliate_test(request):
    """
    Simple test endpoint to check if affiliate API is working
    """
    print(f"🧪 Affiliate test endpoint called by: {request.user}")

    # Get sample product to test price encoding
    sample_product = AffiliateProduct.objects.filter(is_active=True).first()
    price_debug = None
    if sample_product:
        price_debug = {
            'raw_price': sample_product.price,
            'price_length': len(sample_product.price),
            'price_bytes': [ord(c) for c in sample_product.price[:10]],  # First 10 chars
            'formatted_price': sample_product.get_formatted_price()
        }

    return Response({
        'success': True,
        'message': 'Affiliate API is working!',
        'user': request.user.username,
        'total_products': AffiliateProduct.objects.filter(is_active=True).count(),
        'price_debug': price_debug
    })
