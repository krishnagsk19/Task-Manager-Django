from django.contrib.auth.models import User
from rest_framework import generics, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from tasks.models import Category, Task
from .permissions import IsOwner
from .serializers import (
    CategorySerializer,
    TaskSerializer,
    RegisterSerializer,
    UserSerializer,
)


@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    return Response({"status": "ok"})


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


class MeView(generics.RetrieveAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


class CategoryViewSet(viewsets.ModelViewSet):
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated, IsOwner]

    def get_queryset(self):
        return Category.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated, IsOwner]
    filterset_fields = ['status', 'priority', 'category']
    search_fields = ['title', 'description']
    ordering_fields = ['due_date', 'created_at', 'priority']
    ordering = ['-created_at']

    def get_queryset(self):
        return (
            Task.objects.select_related('user', 'category')
            .filter(user=self.request.user)
            .order_by('-created_at')
        )

    def perform_create(self, serializer):
        category = serializer.validated_data.get('category')
        if category and category.user != self.request.user:
            raise PermissionDenied("You cannot assign a category that belongs to another user.")
        serializer.save(user=self.request.user)

    def perform_update(self, serializer):
        category = serializer.validated_data.get('category')
        if category and category.user != self.request.user:
            raise PermissionDenied("You cannot assign a category that belongs to another user.")
        serializer.save()
