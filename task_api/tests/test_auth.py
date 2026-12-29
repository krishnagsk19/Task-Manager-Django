from django.contrib.auth.models import User
from django.core.cache import cache
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase


class AuthTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.register_url = reverse("auth-register")
        self.login_url = reverse("token-obtain-pair")
        self.user_data = {
            "username": "krishna",
            "email": "krishna@example.com",
            "password": "StrongPassword123!",
        }

    def test_register_success(self):
        response = self.client.post(self.register_url, self.user_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.count(), 1)
        self.assertNotIn("password", response.data)

    def test_register_duplicate_email_fails(self):
        User.objects.create_user(**self.user_data)
        response = self.client.post(
            self.register_url,
            {"username": "otheruser", "email": "KRISHNA@example.com", "password": "StrongPassword123!"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_returns_jwt_tokens(self):
        User.objects.create_user(**self.user_data)
        response = self.client.post(
            self.login_url,
            {"username": "krishna", "password": "StrongPassword123!"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_login_throttling_blocks_after_five_attempts(self):
        User.objects.create_user(**self.user_data)
        for _ in range(5):
            self.client.post(
                self.login_url,
                {"username": "krishna", "password": "WrongPassword!"},
                format="json",
            )
        response = self.client.post(
            self.login_url,
            {"username": "krishna", "password": "WrongPassword!"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_429_TOO_MANY_REQUESTS)
