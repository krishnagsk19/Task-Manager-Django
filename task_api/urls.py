from django.urls import path
from .views import (
    health_check,
    CategoryListView,
    CategoryDetailView,
    TaskListView,
    TaskDetailView,
)

urlpatterns = [
    path('health/', health_check, name='health-check'),
    path('categories/', CategoryListView.as_view(), name='category-list'),
    path('categories/<int:pk>/', CategoryDetailView.as_view(), name='category-detail'),
    path('tasks/', TaskListView.as_view(), name='task-list'),
    path('tasks/<int:pk>/', TaskDetailView.as_view(), name='task-detail'),
]
