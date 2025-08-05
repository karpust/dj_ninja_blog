import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient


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
def test_register_existing_username():
    User.objects.create_user(username="existing", password="test123")
    client = APIClient()
    payload = {
        "username": "existing",
        "password": "newpassword"
    }
    response = client.post("/api/auth/register/", payload, format="json")

    assert response.status_code == 400
    response_json = response.json()
    assert "Username already taken" in str(response_json)
