from core_apps.iam.exceptions import (
    AccountLockedException,
    InactiveAccountException,
    InvalidActivationException,
    InvalidCredentialException,
    InvalidOtpException,
    JwtTokenInvalidException,
    OtpExpiredException,
)
from django.utils.translation import gettext_lazy as _
from rest_framework import status


def test_invalid_activation_exception_default_locked_until():
    exc = InvalidActivationException()

    assert exc.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    assert exc.detail == _("This activation link is no longer valid. Please log in or request a new link.")
    assert exc.errors is None


def test_invalid_credential_exception():
    exc = InvalidCredentialException()

    assert exc.status_code == status.HTTP_401_UNAUTHORIZED
    assert exc.detail == _("The email or password you entered is incorrect.")
    assert exc.errors is None


def test_inactive_account_exception():
    exc = InactiveAccountException()

    assert exc.status_code == status.HTTP_403_FORBIDDEN
    assert exc.detail == _("Your account is not active yet. Please check your email to activate it.")
    assert exc.errors is None


def test_account_locked_exception_default_locked_until():
    exc = AccountLockedException()

    assert exc.status_code == status.HTTP_423_LOCKED
    assert exc.detail == _("Your account has been locked. Please contact support or try again later.")
    assert exc.errors is None


def test_account_locked_exception_custom_locked_until():
    exc = AccountLockedException("2001-01-01 01:01:01")

    assert exc.status_code == status.HTTP_423_LOCKED
    assert exc.detail == _(
        "Your account has been locked until 2001-01-01 01:01:01. Please contact support or try again later."
    )
    assert exc.errors is None


def test_otp_expired_exception():
    exc = OtpExpiredException()

    assert exc.status_code == status.HTTP_410_GONE
    assert exc.detail == _("OTP has expired. Please try login again.")
    assert exc.errors is None


def test_invalid_otp_exception():
    exc = InvalidOtpException()

    assert exc.status_code == status.HTTP_401_UNAUTHORIZED
    assert exc.detail == _("Invalid OTP code.")
    assert exc.errors is None


def test_jwt_token_invalid_exception():
    exc = JwtTokenInvalidException()

    assert exc.status_code == status.HTTP_401_UNAUTHORIZED
    assert exc.detail == _("JWT token invalid.")
    assert exc.errors is None
