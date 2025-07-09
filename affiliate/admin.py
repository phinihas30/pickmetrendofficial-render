from django.contrib import admin
from django import forms
from .models import AffiliateProduct, AffiliateClick


class AffiliateProductForm(forms.ModelForm):
    """
    Custom form for AffiliateProduct with enhanced affiliate_link field
    """
    class Meta:
        model = AffiliateProduct
        fields = '__all__'
        widgets = {
            'affiliate_link': forms.Textarea(attrs={
                'rows': 3,
                'cols': 80,
                'placeholder': 'Paste your full Amazon affiliate link here (supports up to 1000 characters)',
                'style': 'font-family: monospace; font-size: 12px;'
            }),
            'title': forms.TextInput(attrs={
                'size': 80,
                'placeholder': 'Enter product title'
            }),
            'image_url': forms.URLInput(attrs={
                'size': 80,
                'placeholder': 'Enter product image URL'
            }),
            'price': forms.TextInput(attrs={
                'placeholder': 'e.g., ₹1,999 or 1999'
            })
        }


@admin.register(AffiliateProduct)
class AffiliateProductAdmin(admin.ModelAdmin):
    """
    Admin interface for AffiliateProduct with enhanced affiliate link support
    """
    form = AffiliateProductForm
    list_display = ['title', 'price', 'reward_tokens', 'is_active', 'short_affiliate_link', 'created_at']
    list_filter = ['is_active', 'reward_tokens', 'created_at']
    search_fields = ['title', 'price']
    readonly_fields = ['id', 'created_at', 'updated_at']
    list_editable = ['is_active', 'reward_tokens']

    fieldsets = (
        ('Product Information', {
            'fields': ('title', 'image_url', 'price', 'affiliate_link')
        }),
        ('Reward Settings', {
            'fields': ('reward_tokens', 'is_active')
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )

    def short_affiliate_link(self, obj):
        """Display a shortened version of the affiliate link in list view"""
        if len(obj.affiliate_link) > 50:
            return f"{obj.affiliate_link[:47]}..."
        return obj.affiliate_link
    short_affiliate_link.short_description = 'Affiliate Link'


@admin.register(AffiliateClick)
class AffiliateClickAdmin(admin.ModelAdmin):
    """
    Admin interface for AffiliateClick
    """
    list_display = ['user', 'product', 'tokens_rewarded', 'timestamp', 'ip_address']
    list_filter = ['tokens_rewarded', 'timestamp']
    search_fields = ['user__username', 'user__email', 'product__title']
    readonly_fields = ['id', 'user', 'product', 'tokens_rewarded', 'timestamp', 'ip_address']

    def has_add_permission(self, request):
        # Prevent manual creation of clicks through admin
        return False

    def has_change_permission(self, request, obj=None):
        # Make clicks read-only
        return False
