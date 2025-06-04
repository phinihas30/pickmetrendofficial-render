"""
Debug URLs for production troubleshooting.
"""

from django.urls import path
from . import debug_views

urlpatterns = [
    path('info/', debug_views.debug_product_info, name='debug_product_info'),
    path('admin-form/', debug_views.debug_admin_form, name='debug_admin_form'),
    path('', debug_views.debug_system_info, name='debug_system_info'),
]
