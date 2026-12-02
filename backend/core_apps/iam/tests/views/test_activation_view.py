from datetime import timedelta

import pytest
from core_apps.iam.services.activation_service import ActivationService
from core_apps.users.models import User
from django.core.cache import cache
from django.urls import reverse
from django.utils import timezone
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from rest_framework import status


@pytest.fixture(autouse=True)
def clear_cache():
    cache.clear()


pytestmark = pytest.mark.django_db

url = reverse("activation")


@pytest.fixture()
def user(user_factory):
    user = user_factory.create(
        email="test@example.com",
        account_status=User.AccountStatus.INACTIVE,
        activation_token=ActivationService._hmac_hash("test_token"),
        activation_expires_at=timezone.now() + timedelta(hours=2),
    )
    return user


@pytest.fixture
def valid_data(user):
    uid = urlsafe_base64_encode(force_bytes(user.id))
    return {
        "uid": uid,
        "token": "test_token",
    }


def test_activation_success_updates_user_fields_in_db(api_client, valid_data, user):
    api_client.post(url, valid_data)

    user.refresh_from_db()

    assert user.account_status == User.AccountStatus.ACTIVE
    assert user.activated_at is not None
    assert user.activation_token is None
    assert user.activation_expires_at is None


def test_successful_activation_response(api_client, valid_data):
    response = api_client.post(url, valid_data)
    data = response.json()

    assert response.status_code == status.HTTP_200_OK
    assert data["status"] == 200
    assert data["message"] == "Your account has been successfully activated."


def test_invalid_token_returns_422(api_client, valid_data):
    invalid_data = {**valid_data, "token": "wrong_token"}

    response = api_client.post(url, invalid_data)
    data = response.json()

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    assert data["status"] == 422
    assert (
        data["message"]
        == "This activation link is no longer valid. Please log in or request a new link."
    )


def test_non_existing_uid_returns_422(api_client, valid_data):
    invalid_data = {**valid_data, "uid": "non_existing_uid"}

    response = api_client.post(url, invalid_data)
    data = response.json()

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    assert data["status"] == 422
    assert (
        data["message"]
        == "This activation link is no longer valid. Please log in or request a new link."
    )


def test_activation_user_with_expired_activation_returns_422(
    api_client, valid_data, user
):
    user.activation_expires_at = timezone.now() - timedelta(hours=2)
    user.save()

    response = api_client.post(url, valid_data)
    data = response.json()

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    assert data["status"] == 422
    assert (
        data["message"]
        == "This activation link is no longer valid. Please log in or request a new link."
    )


def test_activation_active_user_returns_422(api_client, valid_data, user):
    user.account_status = "active"
    user.save()

    response = api_client.post(url, valid_data)
    data = response.json()

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    assert data["status"] == 422
    assert (
        data["message"]
        == "This activation link is no longer valid. Please log in or request a new link."
    )


def test_activation_locked_user_returns_422(api_client, valid_data, user):
    user.account_status = "active"
    user.save()

    response = api_client.post(url, valid_data)
    data = response.json()

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    assert data["status"] == 422
    assert (
        data["message"]
        == "This activation link is no longer valid. Please log in or request a new link."
    )


def test_activation_with_validation_error_response(api_client, valid_data):
    invalid_data = {**valid_data, "token": ""}
    response = api_client.post(url, invalid_data)

    data = response.json()
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "This field may not be blank." in data["errors"]["token"]


def test_activation_too_many_requests_response(api_client, valid_data):
    limit_per_minute = 5

    for i in range(limit_per_minute):
        response = api_client.post(url, valid_data)

    response = api_client.post(url, valid_data)

    json = response.json()
    assert response.status_code == status.HTTP_429_TOO_MANY_REQUESTS
    assert "Too many requests. Try again in 1 minute." in json["message"]
    assert "data" not in json
    assert json["status"] == 429
