from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# Create a router for the API
router = DefaultRouter()
router.register(r'api/members', views.TeamMemberViewSet, basename='team-member')

urlpatterns = [
    # Frontend view
    path('', views.team_view, name='team'),

    # API endpoints
    path('', include(router.urls)),
]
