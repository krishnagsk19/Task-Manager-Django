from datetime import timedelta
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase
from tasks.models import Category, Task


class TaskCRUDTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="alice", password="Password123!")
        self.category = Category.objects.create(name="Backend")
        self.client.force_authenticate(user=self.user)
        self.list_url = reverse("task-list")

    def test_create_task(self):
        payload = {
            "title": "Build API tests",
            "description": "Cover CRUD and RBAC",
            "category": self.category.id,
            "priority": "high",
            "status": "in_progress",
            "due_date": str(timezone.localdate() + timedelta(days=3)),
        }
        response = self.client.post(self.list_url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Task.objects.count(), 1)
        self.assertEqual(Task.objects.first().user, self.user)

    def test_high_priority_without_due_date_fails(self):
        payload = {"title": "Urgent task", "priority": "high", "status": "todo"}
        response = self.client.post(self.list_url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_and_delete_task(self):
        task = Task.objects.create(user=self.user, title="Initial title", status="todo")
        detail_url = reverse("task-detail", args=[task.id])

        patch_res = self.client.patch(detail_url, {"status": "done"}, format="json")
        self.assertEqual(patch_res.status_code, status.HTTP_200_OK)
        task.refresh_from_db()
        self.assertEqual(task.status, "done")

        del_res = self.client.delete(detail_url)
        self.assertEqual(del_res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Task.objects.count(), 0)
