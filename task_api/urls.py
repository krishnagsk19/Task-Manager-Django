from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import health_check, CategoryViewSet, TaskViewSet

router = DefaultRouter()
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'tasks', TaskViewSet, basename='task')

urlpatterns = [
    path('health/', health_check, name='health-check'),
    path('', include(router.urls)),
]
