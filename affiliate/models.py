from django.db import models
from django.contrib.auth.models import User
import uuid


class AffiliateProduct(models.Model):
    """
    Model for storing Amazon affiliate products
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255, help_text="Product title")
    image_url = models.URLField(help_text="Product image URL")
    price = models.CharField(max_length=50, help_text="Product price (e.g., ₹1,999)")
    affiliate_link = models.URLField(max_length=1000, help_text="Amazon affiliate link (supports long URLs)")
    reward_tokens = models.PositiveIntegerField(default=1, help_text="Tokens rewarded for clicking")
    is_active = models.BooleanField(default=True, help_text="Whether product is active")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.price}"

    def get_formatted_price(self):
        """Ensure price has proper INR symbol"""
        if not self.price.startswith('₹'):
            return f"₹{self.price}"
        return self.price


class AffiliateClick(models.Model):
    """
    Model for tracking affiliate product clicks and token rewards
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='affiliate_clicks')
    product = models.ForeignKey(AffiliateProduct, on_delete=models.CASCADE, related_name='clicks')
    tokens_rewarded = models.PositiveIntegerField(help_text="Tokens given for this click")
    timestamp = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        ordering = ['-timestamp']
        # Prevent duplicate clicks from same user for same product within short time
        unique_together = ['user', 'product']

    def __str__(self):
        return f"{self.user.username} clicked {self.product.title} - {self.tokens_rewarded} tokens"
