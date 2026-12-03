import hashlib
import hmac
from datetime import timedelta
from unittest.mock import patch

import pytest
from core_apps.iam.exceptions import (
    AccountLockedException,
    InactiveAccountException,
    InvalidOtpException,
    OtpExpiredException,
)
from core_apps.iam.services.otp_service import OtpService
from core_apps.users.exceptions import UserNotFoundException
from core_apps.users.models import User
from django.conf import settings
from django.utils import timezone
from freezegun import freeze_time

pytestmark = pytest.mark.django_db


@pytest.fixture
def user(user_factory):
    return user_factory.create(
        account_status=User.AccountStatus.ACTIVE,
        otp_code=None,
        otp_expires_at=None,
    )


@freeze_time("2001-01-01 01:01:01")
@patch("secrets.randbelow", return_value=123456)
def test_generate_otp_returns_otp_code_end_expiry(user):
    otp_code, otp_expiry = OtpService.generate_otp(user)

    assert len(otp_code) == 6
    assert otp_code.isdigit()
    assert otp_code == "123456"
    assert otp_expiry.strftime("%Y-%m-%d %H:%M:%S") == "2001-01-01 01:06:01"


@freeze_time("2001-01-01 01:01:01")
@patch("secrets.randbelow", return_value="123456")
def test_generate_otp_sets_user_fields(user):
    fixed_now = timezone.now()

    OtpService.generate_otp(user)

    assert user.otp_code == OtpService._hmac_hash("123456")
    assert user.otp_expires_at == fixed_now + timedelta(minutes=OtpService.OTP_LIFETIME_IN_MINUTES)


def test_generate_otp_produce_different_codes(user):
    otp1, _ = OtpService.generate_otp(user)
    otp2, _ = OtpService.generate_otp(user)

    assert otp1 != otp2
    assert user.otp_code == OtpService._hmac_hash(otp2)


def test_verify_otp_raise_if_user_otp_code_is_none(user):

    with pytest.raises(OtpExpiredException) as exc:
        OtpService.verify_otp(user, "123456")

    assert "OTP has expired. Please try login again." in str(exc.value)


def test_verify_otp_raise_if_user_otp_expired(user):
    user.otp_code = OtpService._hmac_hash("123456")
    user.otp_expires_at = timezone.now() - timedelta(minutes=10)
    user.save()

    with pytest.raises(OtpExpiredException) as exc:
        OtpService.verify_otp(user, "123456")

    assert "OTP has expired. Please try login again." in str(exc.value)


def test_verify_otp_raise_if_otp_is_wrong(user):
    user.otp_code = OtpService._hmac_hash("123456")
    user.otp_expires_at = timezone.now() + timedelta(hours=1)
    user.save()

    with pytest.raises(InvalidOtpException) as exc:
        OtpService.verify_otp(user, "wrong otp")

    assert "Invalid OTP code." in str(exc.value)


def test_verify_otp_set_user_otp_fields_as_none_on_success(user):
    user.otp_code = OtpService._hmac_hash("123456")
    user.otp_expires_at = timezone.now() + timedelta(hours=1)
    user.save()

    OtpService.verify_otp(user, "123456")

    assert user.otp_code is None
    assert user.otp_expires_at is None


def test_verify_user_raise_if_user_not_found():

    with pytest.raises(UserNotFoundException) as exc:
        OtpService.verify_user({})  # type: ignore

    assert "User not found." in str(exc.value)


def test_verify_user_raise_if_user_account_status_is_inactive(user):
    user.account_status = User.AccountStatus.INACTIVE
    user.save()

    with pytest.raises(InactiveAccountException) as exc:
        OtpService.verify_user(user)

    assert "Your account is not active yet. Please check your email to activate it." in str(exc.value)


def test_verify_user_raise_if_user_account_status_is_locked(user):
    user.account_status = User.AccountStatus.LOCKED
    user.locked_until = None
    user.save()

    with pytest.raises(AccountLockedException) as exc:
        OtpService.verify_user(user)

    assert "Your account has been locked. Please contact support or try again later." in str(exc.value)


@freeze_time("2001-01-01 01:01:01")
def test_verify_user_raise_if_user_locked_until_is_future(user):
    user.account_status = User.AccountStatus.ACTIVE
    user.locked_until = timezone.now() + timedelta(hours=1)
    user.save()

    with pytest.raises(AccountLockedException) as exc:
        OtpService.verify_user(user)

    assert (
        "Your account has been locked until 2001-01-01 02:01:01+00:00. Please contact support or try again later."
        in str(exc.value)
    )


def test_hmac_hash_produces_expected_hash():
    otp = "123456"
    expected = hmac.new(
        key=settings.SECRET_KEY.encode(),
        msg=otp.encode(),
        digestmod=hashlib.sha256,
    ).hexdigest()

    assert OtpService._hmac_hash(otp) == expected


def test_hmac_hash_produce_same_hash_each_time():
    otp = "123456"

    hash1 = OtpService._hmac_hash(otp)
    hash2 = OtpService._hmac_hash(otp)

    assert hash1 == hash2
    assert isinstance(hash1, str)
    assert len(hash1) == 64
