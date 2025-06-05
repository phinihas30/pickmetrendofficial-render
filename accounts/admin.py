from django.contrib import admin
from .models import UserProfile

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'user_type', 'phone_number', 'country', 'created_at']
    list_filter = ['user_type', 'country']
    search_fields = ['user__username', 'user__email', 'phone_number']
