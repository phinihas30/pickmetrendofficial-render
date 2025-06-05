from django.urls import path
from . import views

app_name = 'service_control_app'  # Changed to avoid namespace conflict

urlpatterns = [
    path('dashboard/', views.service_dashboard, name='dashboard'),
    path('status/', views.service_status, name='status'),
    path('toggle-celery/', views.toggle_celery, name='toggle-celery'),
    path('toggle-redis/', views.toggle_redis, name='toggle-redis'),
]
