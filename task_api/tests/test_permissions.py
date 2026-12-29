from django.contrib.auth.models import Group, User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from tasks.models import Task


class TaskPermissionTests(APITestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(username="alice", password="Password123!")
        self.user_b = User.objects.create_user(username="bob", password="Password123!")
        self.manager = User.objects.create_user(username="manager", password="Password123!")

        managers_group, _ = Group.objects.get_or_create(name="Managers")
        self.manager.groups.add(managers_group)

        self.task_b = Task.objects.create(user=self.user_b, title="Bob's Private Task")
        self.list_url = reverse("task-list")
        self.detail_url = reverse("task-detail", args=[self.task_b.id])

    def test_unauthenticated_request_returns_401(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_user_cannot_read_another_users_task(self):
        self.client.force_authenticate(user=self.user_a)
        response = self.client.get(self.detail_url)
        self.assertIn(response.status_code, [status.HTTP_403_FORBIDDEN, status.HTTP_404_NOT_FOUND])

    def test_manager_can_read_another_users_task(self):
        self.client.force_authenticate(user=self.manager)
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Bob's Private Task")
