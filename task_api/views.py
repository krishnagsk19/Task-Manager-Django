from rest_framework import generics
from rest_framework.decorators import api_view
from rest_framework.response import Response

from tasks.models import Category, Task
from .serializers import CategorySerializer, TaskSerializer


@api_view(['GET'])
def health_check(request):
    return Response({"status": "ok"})


class CategoryListView(generics.ListAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class CategoryDetailView(generics.RetrieveAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class TaskListView(generics.ListAPIView):
    queryset = Task.objects.select_related('user', 'category').all()
    serializer_class = TaskSerializer


class TaskDetailView(generics.RetrieveAPIView):
    queryset = Task.objects.select_related('user', 'category').all()
    serializer_class = TaskSerializer
