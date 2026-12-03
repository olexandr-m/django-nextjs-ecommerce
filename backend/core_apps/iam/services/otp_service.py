import hashlib
import hmac
import secrets
from datetime import datetime, timedelta

from core_apps.iam.exceptions import (
    AccountLockedException,
    InactiveAccountException,
    InvalidOtpException,
    OtpExpiredException,
)
from core_apps.users.exceptions import UserNotFoundException
from core_apps.users.models import User
from django.conf import settings
from django.utils import timezone


class OtpService:
    OTP_LIFETIME_IN_MINUTES = int(getattr(settings, "OTP_LIFETIME_IN_MINUTES", 5))

    @classmethod
    def generate_otp(cls, user: User) -> tuple[str, datetime]:
        otp = str(secrets.randbelow(10**6)).zfill(6)
        expiry_time = timezone.now() + timedelta(minutes=cls.OTP_LIFETIME_IN_MINUTES)
        hashed_otp = cls._hmac_hash(otp)

        user.otp_code = hashed_otp
        user.otp_expires_at = expiry_time
        user.save(update_fields=["otp_code", "otp_expires_at", "updated_at"])

        return otp, expiry_time

    @classmethod
    def verify_otp(cls, user: User, otp: str) -> None:
        expected_hash = user.otp_code
        actual_hash = cls._hmac_hash(otp)

        if not user.otp_code or user.otp_expires_at <= timezone.now():
            raise OtpExpiredException()

        if not secrets.compare_digest(expected_hash, actual_hash):
            raise InvalidOtpException()

        user.otp_code = None
        user.otp_expires_at = None
        user.save(update_fields=["otp_code", "otp_expires_at", "updated_at"])

    @classmethod
    def verify_user(cls, user: User | None) -> None:
        if not user:
            raise UserNotFoundException()

        if user.account_status == User.AccountStatus.INACTIVE:
            raise InactiveAccountException()

        if user.account_status == User.AccountStatus.LOCKED or (
            user.locked_until and user.locked_until > timezone.now()
        ):
            raise AccountLockedException(locked_until=user.locked_until)

    @classmethod
    def _hmac_hash(cls, otp: str) -> str:
        return hmac.new(
            key=settings.SECRET_KEY.encode(),
            msg=otp.encode(),
            digestmod=hashlib.sha256,
        ).hexdigest()
