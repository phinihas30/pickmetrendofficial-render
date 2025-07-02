from django.contrib import admin
from .models import AffiliateProduct, AffiliateClick


@admin.register(AffiliateProduct)
class AffiliateProductAdmin(admin.ModelAdmin):
    """
    Admin interface for AffiliateProduct
    """
    list_display = ['title', 'price', 'reward_tokens', 'is_active', 'created_at']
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
