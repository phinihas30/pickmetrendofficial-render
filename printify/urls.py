from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PrintifyViewSet

router = DefaultRouter()
router.register(r'printify', PrintifyViewSet, basename='printify')

urlpatterns = [
    path('', include(router.urls)),
]
