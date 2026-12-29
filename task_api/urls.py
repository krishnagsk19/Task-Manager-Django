from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    health_check,
    RegisterView,
    ThrottledTokenObtainPairView,
    MeView,
    CategoryViewSet,
    TaskViewSet,
)

router = DefaultRouter()
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'tasks', TaskViewSet, basename='task')

urlpatterns = [
    path('health/', health_check, name='health-check'),
    path('auth/register/', RegisterView.as_view(), name='auth-register'),
    path('auth/login/', ThrottledTokenObtainPairView.as_view(), name='token-obtain-pair'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    path('auth/me/', MeView.as_view(), name='auth-me'),
    path('', include(router.urls)),
]
