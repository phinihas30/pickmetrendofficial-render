from rest_framework import generics, permissions, status
from rest_framework.response import Response
from django.db import transaction
from .models import AffiliateProduct, AffiliateClick
from .serializers import AffiliateProductSerializer, AffiliateClickSerializer


class AffiliateProductListView(generics.ListAPIView):
    """
    API endpoint to get all active affiliate products
    """
    serializer_class = AffiliateProductSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return AffiliateProduct.objects.filter(is_active=True)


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
