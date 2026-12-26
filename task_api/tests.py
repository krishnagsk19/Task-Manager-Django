from datetime import timedelta
from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase
from tasks.models import Category, Task


class TaskManagerAPITests(APITestCase):
    def setUp(self):
        # Create two separate users to test data isolation
        self.user1 = User.objects.create_user(
            username="alice", email="alice@example.com", password="Password123!"
        )
        self.user2 = User.objects.create_user(
            username="bob", email="bob@example.com", password="Password123!"
        )

        # Create global categories & user-isolated tasks
        self.cat_work = Category.objects.create(name="Work")
        self.cat_personal = Category.objects.create(name="Personal")

        self.task_alice = Task.objects.create(
            user=self.user1,
            category=self.cat_work,
            title="Deploy DRF API",
            priority="high",
            status="todo",
            due_date=timezone.localdate() + timedelta(days=2),
        )
        self.task_bob = Task.objects.create(
            user=self.user2,
            category=self.cat_personal,
            title="Bob Private Task",
            priority="low",
            status="todo",
        )

        self.login_url = "/api/auth/login/"
        self.tasks_url = "/api/tasks/"
        self.categories_url = "/api/categories/"

    def authenticate_as(self, username, password="Password123!"):
        res = self.client.post(
            self.login_url,
            {"username": username, "password": password},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        token = res.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    # --- 1. Authentication Tests ---
    def test_unauthenticated_access_blocked_with_standard_envelope(self):
        res = self.client.get(self.tasks_url)
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertFalse(res.data["success"])
        self.assertEqual(res.data["error"], "Authentication Failed")

    def test_user_registration_and_login(self):
        reg_res = self.client.post(
            "/api/auth/register/",
            {
                "username": "charlie",
                "email": "charlie@example.com",
                "password": "Password123!",
            },
            format="json",
        )
        self.assertEqual(reg_res.status_code, status.HTTP_201_CREATED)
        self.authenticate_as("charlie")
        me_res = self.client.get("/api/auth/me/")
        self.assertEqual(me_res.status_code, status.HTTP_200_OK)
        self.assertEqual(me_res.data["username"], "charlie")

    # --- 2. User Isolation Tests ---
    def test_user_only_sees_own_tasks(self):
        self.authenticate_as("alice")
        res = self.client.get(self.tasks_url)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 1)
        self.assertEqual(res.data["results"][0]["title"], "Deploy DRF API")

    def test_user_cannot_access_another_users_task(self):
        self.authenticate_as("alice")
        res = self.client.get(f"{self.tasks_url}{self.task_bob.id}/")
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)
        self.assertFalse(res.data["success"])
        self.assertEqual(res.data["error"], "Resource Not Found")

    # --- 3. Validation & Error Handling Tests ---
    def test_duplicate_category_rejected(self):
        self.authenticate_as("alice")
        res = self.client.post(
            self.categories_url,
            {"name": "Work"},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("name", res.data["errors"])

    def test_short_title_validation(self):
        self.authenticate_as("alice")
        res = self.client.post(
            self.tasks_url,
            {"title": "Hi", "priority": "low"},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(res.data["error"], "Validation Error")
        self.assertIn("title", res.data["errors"])

    def test_high_priority_requires_due_date(self):
        self.authenticate_as("alice")
        res = self.client.post(
            self.tasks_url,
            {"title": "Urgent Server Patch", "priority": "high"},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("due_date", res.data["errors"])

    def test_past_due_date_rejected(self):
        self.authenticate_as("alice")
        yesterday = (timezone.localdate() - timedelta(days=1)).isoformat()
        res = self.client.post(
            self.tasks_url,
            {"title": "Expired Task", "priority": "low", "due_date": yesterday},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("due_date", res.data["errors"])

    # --- 4. Search & Filtering Tests ---
    def test_search_and_filter_tasks(self):
        self.authenticate_as("alice")
        res = self.client.get(f"{self.tasks_url}?search=Deploy&priority=high")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 1)

        empty_res = self.client.get(f"{self.tasks_url}?search=NonExistentTerm")
        self.assertEqual(empty_res.status_code, status.HTTP_200_OK)
        self.assertEqual(empty_res.data["count"], 0)
