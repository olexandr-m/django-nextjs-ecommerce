from datetime import timedelta
from unittest.mock import patch

import pytest
from core_apps.iam.services.activation_service import ActivationService
from core_apps.users.models import User
from django.core import mail
from django.core.cache import cache
from django.urls import reverse
from django.utils import timezone
from rest_framework import status

pytestmark = pytest.mark.django_db

url = reverse("resend_activation")


@pytest.fixture(autouse=True)
def clear_cache():
    cache.clear()


@pytest.fixture()
def user(user_factory):
    user = user_factory.create(
        email="test@example.com",
        account_status=User.AccountStatus.INACTIVE,
        activation_token=ActivationService._hmac_hash("test_token"),
        activation_expires_at=timezone.now() - timedelta(hours=2),
    )
    return user


@pytest.fixture
def valid_data(user):
    return {
        "email": user.email,
    }


def test_resend_activation_success_generates_token(api_client, valid_data, user):
    api_client.post(url, valid_data, format="json")

    user = User.objects.get(email=valid_data["email"])

    assert user.activation_token is not None
    assert user.activation_expires_at > timezone.now()


def test_resend_activation_success_sends_activation_email(api_client, valid_data):
    with patch("django.db.transaction.on_commit", side_effect=lambda func: func()):
        api_client.post(url, valid_data, format="json")

    assert len(mail.outbox) == 1
    email = mail.outbox[0]
    assert email.subject == "Activate your account."


def test_resend_activation_fail_do_not_generate_token(api_client, valid_data, user):
    invalid_email = {**valid_data, "email": "not_existing@email.com"}

    with patch("django.db.transaction.on_commit", side_effect=lambda func: func()):
        api_client.post(url, invalid_email, format="json")

    user = User.objects.get(email=user.email)

    assert user.activation_token is not None
    assert user.activation_expires_at < timezone.now()


def test_resend_activation_fail_do_not_send_email(api_client, valid_data):
    invalid_email = {**valid_data, "email": "not_existing@email.com"}

    with patch("django.db.transaction.on_commit", side_effect=lambda func: func()):
        api_client.post(url, invalid_email, format="json")

    assert len(mail.outbox) == 0


def test_resend_activation_returns_success_response_even_when_user_do_not_exists(api_client, valid_data):
    invalid_email = {**valid_data, "email": "not_existing@email.com"}

    response = api_client.post(url, invalid_email, format="json")

    assert response.status_code == status.HTTP_200_OK


def test_resend_activation_returns_success_response_even_when_user_account_status_is_not_inactive(
    api_client, valid_data, user
):
    user.account_status = User.AccountStatus.ACTIVE
    user.save()

    response = api_client.post(url, valid_data, format="json")

    assert response.status_code == status.HTTP_200_OK


def test_resend_activation_success_response(api_client, valid_data):
    response = api_client.post(url, valid_data)
    data = response.json()

    assert response.status_code == status.HTTP_200_OK
    assert data["status"] == 200
    assert (
        data["message"]
        == "If an account is associated with this email and requires activation, an email has been sent. Please check your inbox."
    )
    assert "data" not in data


def test_resend_activation_with_validation_error_response(api_client, valid_data):
    invalid_data = {**valid_data, "email": ""}
    response = api_client.post(url, invalid_data)

    data = response.json()
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "This field may not be blank." in data["errors"]["email"]


def test_resend_activation_too_many_requests_response(api_client, valid_data):
    limit_per_minute = 5

    for i in range(limit_per_minute):
        response = api_client.post(url, valid_data)

    response = api_client.post(url, valid_data)

    json = response.json()
    assert response.status_code == status.HTTP_429_TOO_MANY_REQUESTS
    assert "Too many requests. Try again in 1 minute." in json["message"]
    assert "data" not in json
    assert json["status"] == 429
