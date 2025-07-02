from rest_framework import serializers
from .models import AffiliateProduct, AffiliateClick


class AffiliateProductSerializer(serializers.ModelSerializer):
    """
    Serializer for AffiliateProduct model
    """
    class Meta:
        model = AffiliateProduct
        fields = [
            'id',
            'title',
            'image_url',
            'price',
            'affiliate_link',
            'reward_tokens',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class AffiliateClickSerializer(serializers.ModelSerializer):
    """
    Serializer for creating affiliate clicks
    """
    product_id = serializers.UUIDField(write_only=True)
    
    class Meta:
        model = AffiliateClick
        fields = [
            'id',
            'product_id',
            'tokens_rewarded',
            'timestamp'
        ]
        read_only_fields = ['id', 'tokens_rewarded', 'timestamp']

    def create(self, validated_data):
        """
        Create affiliate click and reward tokens to user
        """
        from wallet.models import Wallet
        
        user = self.context['request'].user
        product_id = validated_data.pop('product_id')
        
        try:
            product = AffiliateProduct.objects.get(id=product_id, is_active=True)
        except AffiliateProduct.DoesNotExist:
            raise serializers.ValidationError("Product not found or inactive")
        
        # Check if user already clicked this product (prevent duplicate rewards)
        if AffiliateClick.objects.filter(user=user, product=product).exists():
            raise serializers.ValidationError("You have already earned tokens for this product")
        
        # Get user's wallet
        wallet, created = Wallet.objects.get_or_create(user=user)
        
        # Create the click record
        click = AffiliateClick.objects.create(
            user=user,
            product=product,
            tokens_rewarded=product.reward_tokens,
            ip_address=self.context['request'].META.get('REMOTE_ADDR')
        )
        
        # Reward tokens to user's wallet
        wallet.add_tokens(
            amount=product.reward_tokens,
            transaction_type='affiliate_click',
            description=f"Affiliate click reward for {product.title}"
        )
        
        return click
