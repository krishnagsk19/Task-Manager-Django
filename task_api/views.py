from rest_framework import viewsets
from rest_framework.decorators import api_view
from rest_framework.response import Response

from tasks.models import Category, Task
from .serializers import CategorySerializer, TaskSerializer


@api_view(['GET'])
def health_check(request):
    return Response({"status": "ok"})


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.select_related('user', 'category').all()
    serializer_class = TaskSerializer

    def perform_create(self, serializer):
        # Automatically attach the logged-in user so the client never sends it
        serializer.save(user=self.request.user)
