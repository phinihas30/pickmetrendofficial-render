from django.urls import path
from . import views

app_name = 'affiliate'

urlpatterns = [
    # Test endpoint
    path('test/', views.affiliate_test, name='affiliate-test'),

    # Get all affiliate products
    path('products/', views.AffiliateProductListView.as_view(), name='product-list'),

    # Log affiliate click and reward tokens
    path('click/', views.AffiliateClickCreateView.as_view(), name='click-create'),
]
