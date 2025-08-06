import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken


# ----------------------------------------------------------------------------- register
@pytest.mark.django_db
def test_successful_registration():
    client = APIClient()
    payload = {
        "username": "new_user",
        "password": "securepassword123"
    }
    response = client.post("/api/auth/register/", payload, format="json")

    assert response.status_code == 200
    response_json = response.json()
    assert response_json["username"] == "new_user"


@pytest.mark.django_db
def test_registration_username_taken(create_user):
    create_user(username="existing_user", password="password123")
    client = APIClient()
    payload = {
        "username": "existing_user",
        "password": "somepassword"
    }
    response = client.post("/api/auth/register/", payload, format="json")

    assert response.status_code == 400 or response.status_code == 422
    data = response.json()
    # ошибка имени пользователя
    assert "username" in str(data).lower() or "already exists" in str(data).lower()


# ----------------------------------------------------------------------------- login
@pytest.mark.django_db
def test_login_success(api_client, create_user):
    user = create_user(username="testuser", password="testpass123")
    payload = {"username": "testuser", "password": "testpass123"}

    response = api_client.post("/api/auth/login/", payload, format="json")

    assert response.status_code == 200
    data = response.json()
    assert "access" in data
    assert "refresh" in data


@pytest.mark.django_db
def test_login_invalid_credentials(api_client):
    payload = {"username": "wronguser", "password": "wrongpass"}

    response = api_client.post("/api/auth/login/", payload, format="json")

    assert response.status_code == 401
    data = response.json()
    assert data["detail"] == "Invalid username or password"


# ----------------------------------------------------------------------------- logout
@pytest.mark.django_db
def test_logout_success(api_client, create_user):
    user = create_user(username="testuser", password="testpass123")
    refresh = RefreshToken.for_user(user)
    payload = {"refresh": str(refresh)}

    response = api_client.post("/api/auth/logout/", payload, format="json")

    assert response.status_code == 200
    data = response.json()
    assert data["detail"] == "Successfully logged out"


@pytest.mark.django_db
def test_logout_invalid_token(api_client):
    payload = {"refresh": "invalidtoken"}

    response = api_client.post("/api/auth/logout/", payload, format="json")

    assert response.status_code == 400
    data = response.json()
    assert data["detail"] == "Invalid or expired token"
