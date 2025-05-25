from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views
from .views_debug import debug_productimage, debug_printify_api, test_sync_products

router = DefaultRouter()
router.register('categories', views.CategoryViewSet)
router.register('items', views.ProductViewSet)
router.register('images', views.ProductImageViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('upload-csv/', views.upload_csv_view, name='upload_csv'),
    path('debug/productimage/', debug_productimage, name='debug_productimage'),
    path('debug/printify/', debug_printify_api, name='debug_printify_api'),
    path('debug/sync/', test_sync_products, name='test_sync_products'),
]