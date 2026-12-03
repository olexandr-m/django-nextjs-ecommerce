from datetime import timedelta

import pytest
from core_apps.iam.exceptions import (
    AccountLockedException,
    InactiveAccountException,
    InvalidCredentialException,
)
from core_apps.iam.services.login_service import LoginService
from core_apps.users.models import User
from django.utils import timezone

pytestmark = pytest.mark.django_db


@pytest.fixture
def user(user_factory):
    return user_factory.create(
        username="test_user",
        password="Password123!",
        account_status=User.AccountStatus.ACTIVE,
    )


@pytest.fixture
def password():
    return "Password123!"


def test_wrong_password_increments_failed_attempts(user):
    start_attempts = user.failed_login_attempts

    with pytest.raises(InvalidCredentialException):
        LoginService.validate_login_attempt(user, "wrong_password")
    user.refresh_from_db()

    assert user.failed_login_attempts == start_attempts + 1


def test_account_gets_locked_after_max_attempts(user):
    user.failed_login_attempts = LoginService.MAX_FAILED_LOGIN_ATTEMPTS - 1
    user.save()

    with pytest.raises(InvalidCredentialException):
        LoginService.validate_login_attempt(user, "wrong_password")
    user.refresh_from_db()

    assert user.account_status == User.AccountStatus.LOCKED
    assert user.locked_until > timezone.now()


def test_wrong_password_raises_invalid_credentials_exception(user):
    with pytest.raises(InvalidCredentialException) as exc:
        LoginService.validate_login_attempt(user, "wrong_password")
    user.refresh_from_db()

    assert "The email or password you entered is incorrect." in str(exc.value)


def test_inactive_account_raises_inactive_account_exception(user, password):
    user.account_status = User.AccountStatus.INACTIVE
    user.save()

    with pytest.raises(InactiveAccountException) as exc:
        LoginService.validate_login_attempt(user, password)

    assert "Your account is not active yet. Please check your email to activate it." in str(exc.value)


def test_locked_account_raises_account_locked_exception(user, password):
    user.account_status = User.AccountStatus.LOCKED
    user.locked_until = timezone.now() + timedelta(hours=2)
    user.save()

    with pytest.raises(AccountLockedException) as exc:
        LoginService.validate_login_attempt(user, password)

    assert "locked until" in str(exc.value)


def test_locked_account_does_not_raises_exception_if_locked_until_is_pass(user, password):
    user.account_status = User.AccountStatus.LOCKED
    user.locked_until = timezone.now() - timedelta(hours=2)
    user.save()

    LoginService.validate_login_attempt(user, password)

    assert user.account_status == User.AccountStatus.ACTIVE


def test_successful_login_resets_failed_attempts(user, password):
    user.failed_login_attempts = 2
    user.locked_until = timezone.now() - timedelta(hours=2)
    user.save()

    LoginService.validate_login_attempt(user, password)
    user.refresh_from_db()

    assert user.failed_login_attempts == 0
    assert user.locked_until is None


def test_failed_login_does_not_lock_before_limit(user):
    user.failed_login_attempts = LoginService.MAX_FAILED_LOGIN_ATTEMPTS - 2
    user.save()

    with pytest.raises(InvalidCredentialException):
        LoginService.validate_login_attempt(user, "wrong_password")
    user.refresh_from_db()

    assert user.account_status == User.AccountStatus.ACTIVE
    assert user.locked_until is None


def test_handle_failed_login_private_method(user):
    user.failed_login_attempts = 2

    LoginService._private_handle_failed_login_attempts(user)
    user.refresh_from_db()

    assert user.failed_login_attempts == 3


def test_reset_failed_login_private_method(user):
    user.failed_login_attempts = 3
    user.account_status = User.AccountStatus.LOCKED
    user.locked_until = timezone.now() + timedelta(hours=10)
    user.save()

    LoginService._private_reset_failed_login_attempts(user)
    user.refresh_from_db()

    assert user.failed_login_attempts == 0
    assert user.account_status == User.AccountStatus.ACTIVE
    assert user.locked_until is None
