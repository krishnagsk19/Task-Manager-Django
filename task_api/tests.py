from datetime import timedelta
from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase
from tasks.models import Category, Task


class TaskManagerAPITests(APITestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(
            username="alice", email="alice@example.com", password="Password123!"
        )
        self.user2 = User.objects.create_user(
            username="bob", email="bob@example.com", password="Password123!"
        )

        self.cat_work = Category.objects.create(name="Work")
        self.cat_personal = Category.objects.create(name="Personal")

        self.task_alice = Task.objects.create(
            user=self.user1,
            category=self.cat_work,
            title="Deploy DRF API",
            description="Push Stage 10 to PythonAnywhere",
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
        self.refresh_url = "/api/auth/refresh/"
        self.tasks_url = "/api/tasks/"
        self.categories_url = "/api/categories/"

    def authenticate_as(self, username, password="Password123!"):
        res = self.client.post(
            self.login_url,
            {"username": username, "password": password},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {res.data['access']}")
        return res.data

    # --- 1. Authentication & Token Lifecycle ---
    def test_unauthenticated_access_blocked_with_standard_envelope(self):
        res = self.client.get(self.tasks_url)
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertFalse(res.data["success"])
        self.assertEqual(res.data["error"], "Authentication Failed")

    def test_user_registration_login_and_me(self):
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

    def test_jwt_token_refresh(self):
        tokens = self.authenticate_as("alice")
        res = self.client.post(
            self.refresh_url,
            {"refresh": tokens["refresh"]},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("access", res.data)

    # --- 2. Full Task & Category CRUD ---
    def test_create_update_and_delete_task(self):
        self.authenticate_as("alice")

        # Create
        create_res = self.client.post(
            self.tasks_url,
            {
                "title": "Write API Documentation",
                "category": self.cat_work.id,
                "priority": "medium",
                "status": "todo",
            },
            format="json",
        )
        self.assertEqual(create_res.status_code, status.HTTP_201_CREATED)
        task_id = create_res.data["id"]

        # Partial Update (PATCH)
        patch_res = self.client.patch(
            f"{self.tasks_url}{task_id}/",
            {"status": "done"},
            format="json",
        )
        self.assertEqual(patch_res.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_res.data["status"], "done")

        # Delete
        del_res = self.client.delete(f"{self.tasks_url}{task_id}/")
        self.assertEqual(del_res.status_code, status.HTTP_204_NO_CONTENT)

    def test_list_and_create_categories(self):
        self.authenticate_as("alice")
        list_res = self.client.get(self.categories_url)
        self.assertEqual(list_res.status_code, status.HTTP_200_OK)

        create_res = self.client.post(
            self.categories_url,
            {"name": "Urgent Ops"},
            format="json",
        )
        self.assertEqual(create_res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(create_res.data["name"], "Urgent Ops")

    # --- 3. User Data Isolation ---
    def test_user_only_sees_own_tasks(self):
        self.authenticate_as("alice")
        res = self.client.get(self.tasks_url)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 1)
        self.assertEqual(res.data["results"][0]["title"], "Deploy DRF API")

    def test_user_cannot_access_or_modify_another_users_task(self):
        self.authenticate_as("alice")
        get_res = self.client.get(f"{self.tasks_url}{self.task_bob.id}/")
        self.assertEqual(get_res.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(get_res.data["error"], "Resource Not Found")

        patch_res = self.client.patch(
            f"{self.tasks_url}{self.task_bob.id}/",
            {"title": "Hacked Title"},
            format="json",
        )
        self.assertEqual(patch_res.status_code, status.HTTP_404_NOT_FOUND)

    # --- 4. Custom Validation & Standardized Error Envelopes ---
    def test_duplicate_category_rejected(self):
        self.authenticate_as("alice")
        res = self.client.post(
            self.categories_url,
            {"name": "work"},  # case-insensitive duplicate check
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

    # --- 5. Pagination, Search, Filtering & Ordering ---
    def test_search_filter_and_ordering(self):
        self.authenticate_as("alice")
        Task.objects.create(
            user=self.user1,
            title="Alpha Low Priority Task",
            priority="low",
            status="done",
        )

        # Filter + Search
        res = self.client.get(f"{self.tasks_url}?search=Deploy&priority=high&status=todo")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 1)

        # Ordering by title ascending
        order_res = self.client.get(f"{self.tasks_url}?ordering=title")
        self.assertEqual(order_res.status_code, status.HTTP_200_OK)
        self.assertEqual(order_res.data["results"][0]["title"], "Alpha Low Priority Task")

    def test_invalid_pagination_page_returns_404_envelope(self):
        self.authenticate_as("alice")
        res = self.client.get(f"{self.tasks_url}?page=99")
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)
        self.assertFalse(res.data["success"])
