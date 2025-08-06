import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def create_user():
    def make_user(username="testuser", password="strongpassword"):
        return User.objects.create_user(username=username, password=password)
    return make_user


@pytest.fixture
def auth_client(create_user):
    def get_auth_client(username="testuser", password="strongpassword"):
        user = create_user(username, password)
        client = APIClient()
        response = client.post("/api/token/pair", {
            "username": username,
            "password": password
        }, format="json")
        assert response.status_code == 200
        token = response.json()["access"]
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        return client, user
    return get_auth_client
