from datetime import timedelta
from unittest.mock import patch

import pytest
from core_apps.iam.services.pending_token_service import PendingTokenService
from core_apps.users.models import User
from django.core import mail
from django.core.cache import cache
from django.db import IntegrityError, transaction
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext as _
from rest_framework import status

pytestmark = pytest.mark.django_db

url = reverse("resend_otp")


@pytest.fixture(autouse=True)
def clear_cache():
    cache.clear()


@pytest.fixture()
def user(user_factory):
    user = user_factory.create(
        email="test@example.com",
        account_status=User.AccountStatus.ACTIVE,
        otp_code=None,
        otp_expires_at=None,
    )
    return user


@pytest.fixture()
def token(transactional_db, user):
    with transaction.atomic():
        token = PendingTokenService.create(user.id, "login_token")

    return token


def test_success_generates_otp(api_client, user, token):
    api_client.post(url, {"pending_token": token})

    user.refresh_from_db()

    assert user.otp_code is not None
    assert user.otp_expires_at >= timezone.now()


def test_success_stores_pending_token_in_cache(api_client, user, token):
    response = api_client.post(url, {"pending_token": token})
    data = response.json()

    pending_token = data["data"]["pending_token"]
    cache_key = PendingTokenService._make_key(context="login_token", token=pending_token)

    assert user.id == cache.get(cache_key)


def test_success_sends_email(api_client, token):
    with patch("django.db.transaction.on_commit", side_effect=lambda func: func()):
        api_client.post(url, {"pending_token": token})

    email = mail.outbox[0]
    assert len(mail.outbox) == 1
    assert email.subject == "Your One-Time Password (OTP)."


def test_success_response(api_client, token):
    response = api_client.post(url, {"pending_token": token})
    data = response.json()

    assert response.status_code == status.HTTP_200_OK
    assert data["status"] == 200
    assert data["message"] == _("OTP has been sent to your email. Please check your inbox to continue.")
    assert data["data"]["pending_token"] is not None


def test_wrong_pending_token_raise_user_not_found_exception(api_client):
    response = api_client.post(url, {"pending_token": "wrong_token"})

    data = response.json()
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert "User not found." in data["message"]


def test_inactive_account_raise_inactive_account_exception(api_client, token, user):
    user.account_status = User.AccountStatus.INACTIVE
    user.save()

    response = api_client.post(url, {"pending_token": token})

    data = response.json()
    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert _("Your account is not active yet. Please check your email to activate it.") in data["message"]


def test_locked_account_raise_account_locked_exception(api_client, token, user):
    user.account_status = User.AccountStatus.LOCKED
    user.save()

    response = api_client.post(url, {"pending_token": token})

    data = response.json()
    assert response.status_code == status.HTTP_423_LOCKED
    assert _("Your account has been locked. Please contact support or try again later.") in data["message"]


def test_locked_account_raise_account_locked_exception_even_if_locked_until_is_past(api_client, token, user):
    user.account_status = User.AccountStatus.LOCKED
    user.locked_until = timezone.now() - timedelta(minutes=5)
    user.save()

    response = api_client.post(url, {"pending_token": token})

    data = response.json()
    assert response.status_code == status.HTTP_423_LOCKED
    assert "Your account has been locked until" in data["message"]


def test_active_account_raise_account_locked_exception_if_locked_until_is_future(api_client, token, user):
    user.locked_until = timezone.now() + timedelta(minutes=5)
    user.save()

    response = api_client.post(url, {"pending_token": token})

    data = response.json()
    assert response.status_code == status.HTTP_423_LOCKED
    assert "Your account has been locked until" in data["message"]


def test_active_account_does_not_raise_account_locked_exception_if_locked_until_is_past(api_client, token, user):
    user.locked_until = timezone.now() - timedelta(minutes=5)
    user.save()

    response = api_client.post(url, {"pending_token": token})

    assert response.status_code == status.HTTP_200_OK


def test_on_transaction_fail_does_not_generates_otp(mocker, api_client, token, user):
    mock_atomic = mocker.patch("django.db.transaction.atomic")
    mock_atomic.return_value.__enter__.side_effect = IntegrityError("Simulated database failure")

    response = api_client.post(url, {"pending_token": token})

    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR

    assert user.otp_code == None
    assert user.otp_expires_at == None


@patch("django.core.cache.cache.set")
@patch("core_apps.iam.views.login_view.LoginView.throttle_classes", [])
def test_on_transaction_fail_does_not_store_pending_token_in_cache(mock_cache_set, mocker, api_client, token):
    mock_atomic = mocker.patch("django.db.transaction.atomic")
    mock_atomic.return_value.__enter__.side_effect = IntegrityError("Simulated database failure")

    response = api_client.post(url, {"pending_token": token})

    called_keys = [call.args[0] for call in mock_cache_set.call_args_list if call.args]
    token_cache_calls = [key for key in called_keys if "login_token" in key]

    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    assert len(token_cache_calls) == 0


def test_on_transaction_fail_does_not_return_token_with_data(mocker, api_client, token):
    mock_atomic = mocker.patch("django.db.transaction.atomic")
    mock_atomic.return_value.__enter__.side_effect = IntegrityError("Simulated database failure")

    response = api_client.post(url, {"pending_token": token})
    data = response.json()

    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    assert "data" not in data


def test_on_transaction_fail_dose_not_send_email(mocker, api_client, token):
    mock_atomic = mocker.patch("django.db.transaction.atomic")
    mock_atomic.return_value.__enter__.side_effect = IntegrityError("Simulated database failure")

    response = api_client.post(url, {"pending_token": token})

    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    assert len(mail.outbox) == 0


def test_validation_error_response(api_client):
    response = api_client.post(url, {"pending_token": ""})

    data = response.json()
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "This field may not be blank." in data["errors"]["pending_token"]


def test_too_many_requests_response(api_client, token):
    limit_per_minute = 5

    for i in range(limit_per_minute):
        response = api_client.post(url, {"pending_token": token})

    response = api_client.post(url, {"pending_token": token})

    json = response.json()
    assert response.status_code == status.HTTP_429_TOO_MANY_REQUESTS
    assert "Too many requests. Try again in 1 minute." in json["message"]
    assert json["status"] == 429
