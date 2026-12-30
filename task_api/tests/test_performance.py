from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from tasks.models import Category, Task


class TaskQueryPerformanceTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="perfuser", password="Password123!")
        self.category = Category.objects.create(name="Performance")
        Task.objects.bulk_create([
            Task(
                user=self.user,
                category=self.category,
                title=f"Task {i}",
                status="todo",
            )
            for i in range(25)
        ])
        self.client.force_authenticate(user=self.user)
        self.list_url = reverse("task-list")

    def test_task_list_avoids_n_plus_one_queries(self):
        with self.assertNumQueries(3):
            response = self.client.get(self.list_url)
            self.assertEqual(response.status_code, status.HTTP_200_OK)
            self.assertEqual(response.data["count"], 25)
