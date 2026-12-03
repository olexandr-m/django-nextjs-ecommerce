from datetime import timedelta
from unittest.mock import patch

import pytest
from core_apps.iam.services.login_service import LoginService
from core_apps.iam.services.pending_token_service import PendingTokenService
from core_apps.users.models import User
from django.core import mail
from django.core.cache import cache
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext as _
from rest_framework import status

pytestmark = pytest.mark.django_db

url = reverse("login")


@pytest.fixture(autouse=True)
def clear_cache():
    cache.clear()


@pytest.fixture(autouse=True)
def user(user_factory):
    user = user_factory.create(
        email="test@example.com",
        account_status=User.AccountStatus.ACTIVE,
        locked_until=None,
        otp_code=None,
        otp_expires_at=None,
        failed_login_attempts=0,
    )
    user.set_password("Password123!")
    user.save()

    return user


@pytest.fixture
def valid_data(user):
    return {
        "email": user.email,
        "password": "Password123!",
    }


def test_success_reset_failed_login_attempts(api_client, user, valid_data):
    user.failed_login_attempts = 3
    user.save()

    api_client.post(url, data=valid_data)
    user.refresh_from_db()

    assert user.failed_login_attempts == 0


def test_success_unlock_user_account_if_locked_until_past(api_client, user, valid_data):
    user.account_status = User.AccountStatus.LOCKED
    user.locked_until = timezone.now() - timedelta(minutes=5)
    user.save()

    api_client.post(url, data=valid_data)
    user.refresh_from_db()

    assert user.account_status == User.AccountStatus.ACTIVE
    assert user.locked_until == None


@pytest.mark.django_db(transaction=True)
def test_success_stores_pending_token_in_cache(api_client, valid_data, user):
    response = api_client.post(url, data=valid_data)
    json = response.json()

    pending_token = json["data"]["pending_token"]
    cache_key = PendingTokenService._make_key(context="login_token", token=pending_token)

    assert user.id == cache.get(cache_key)


def test_success_returns_pending_token_in_data(api_client, valid_data):
    response = api_client.post(url, data=valid_data)

    json = response.json()

    assert json["data"]["pending_token"] is not None


def test_success_generates_otp(api_client, valid_data):
    api_client.post(url, data=valid_data)

    user = User.objects.get(email=valid_data["email"])
    user.refresh_from_db()

    assert user.otp_code is not None
    assert user.otp_expires_at >= timezone.now()


def test_success_sends_email(api_client, valid_data):
    with patch("django.db.transaction.on_commit", side_effect=lambda func: func()):
        api_client.post(url, data=valid_data)

    email = mail.outbox[0]
    assert len(mail.outbox) == 1
    assert email.subject == "Your One-Time Password (OTP)."


def test_successful_login_response(api_client, valid_data):
    response = api_client.post(url, valid_data)
    data = response.json()

    assert response.status_code == status.HTTP_200_OK
    assert data["status"] == 200
    assert data["message"] == _("OTP has been sent to your email. Please check your inbox to continue.")
    assert "pending_token" in data["data"]


def test_not_existing_email_raise_401(api_client, valid_data):
    invalid_data = {**valid_data, "email": "not_existing@email.com"}
    response = api_client.post(url, invalid_data)

    data = response.json()
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert _("The email or password you entered is incorrect.") in data["message"]


def test_wrong_password_raise_401(api_client, valid_data):
    invalid_data = {**valid_data, "password": "wrong password"}
    response = api_client.post(url, invalid_data)

    data = response.json()
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert _("The email or password you entered is incorrect.") in data["message"]


def test_wrong_password_increase_failed_login_attempts(api_client, valid_data, user):
    start_failed_login_attempts = user.failed_login_attempts

    invalid_data = {**valid_data, "password": "wrong Password123!"}
    api_client.post(url, invalid_data)

    user.refresh_from_db()

    assert user.failed_login_attempts == start_failed_login_attempts + 1


def test_wrong_password__do_not_lock_account_if_logging_attempts_under_the_limit(api_client, valid_data, user):
    user.failed_login_attempts = LoginService.MAX_FAILED_LOGIN_ATTEMPTS - 2
    user.save()

    invalid_data = {**valid_data, "password": "wrong Password123!"}
    api_client.post(url, invalid_data)

    user.refresh_from_db()

    assert user.failed_login_attempts == LoginService.MAX_FAILED_LOGIN_ATTEMPTS - 1
    assert user.account_status == User.AccountStatus.ACTIVE


def test_wrong_password_lock_account_if_logging_attempts_over_the_limit(api_client, valid_data, user):
    user.failed_login_attempts = LoginService.MAX_FAILED_LOGIN_ATTEMPTS - 1
    user.save()

    invalid_data = {**valid_data, "password": "wrong Password123!"}
    api_client.post(url, invalid_data)

    user.refresh_from_db()

    assert user.failed_login_attempts == LoginService.MAX_FAILED_LOGIN_ATTEMPTS
    assert user.account_status == User.AccountStatus.LOCKED


def test_inactive_account_raise_403(api_client, valid_data, user):
    user.account_status = User.AccountStatus.INACTIVE
    user.save()

    response = api_client.post(url, valid_data)

    data = response.json()
    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert _("Your account is not active yet. Please check your email to activate it.") in data["message"]


def test_locked_account_raise_423(api_client, valid_data, user):
    user.account_status = User.AccountStatus.LOCKED
    user.locked_until = timezone.now() + timedelta(minutes=5)
    user.save()

    response = api_client.post(url, valid_data)

    data = response.json()
    assert response.status_code == status.HTTP_423_LOCKED
    assert "Your account has been locked until" in data["message"]


@patch("django.core.cache.cache.set")
@patch("core_apps.iam.views.login_view.LoginView.throttle_classes", [])
def test_dose_not_store_pending_token_in_cache_on_fail(mock_cache_set, api_client, user, valid_data):
    user.account_status = User.AccountStatus.INACTIVE
    user.save()

    api_client.post(url, data=valid_data)

    mock_cache_set.assert_not_called()


def test_dose_not_set_otp_on_fail(api_client, user, valid_data):
    user.account_status = User.AccountStatus.INACTIVE
    user.save()

    api_client.post(url, data=valid_data)
    user.refresh_from_db()

    assert user.otp_code == None
    assert user.otp_expires_at == None


def test_dose_not_send_email_on_fail(api_client, user, valid_data):
    user.account_status = User.AccountStatus.INACTIVE
    user.save()

    api_client.post(url, data=valid_data)

    assert len(mail.outbox) == 0


def test_activation_with_validation_error_response(api_client, valid_data):
    invalid_data = {**valid_data, "password": ""}
    response = api_client.post(url, invalid_data)

    data = response.json()
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "This field may not be blank." in data["errors"]["password"]


def test_activation_too_many_requests_response(api_client, valid_data):
    limit_per_minute = 5

    for i in range(limit_per_minute):
        response = api_client.post(url, valid_data)

    response = api_client.post(url, valid_data)

    json = response.json()
    assert response.status_code == status.HTTP_429_TOO_MANY_REQUESTS
    assert "Too many requests. Try again in 1 minute." in json["message"]
    assert json["status"] == 429
