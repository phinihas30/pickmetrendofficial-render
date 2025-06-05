from django.urls import path
from . import views

urlpatterns = [
    path('test-template/', views.test_template_view, name='test_template'),
    path('api/settings/', views.site_settings_api, name='site_settings_api'),
]
