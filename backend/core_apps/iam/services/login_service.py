from datetime import timedelta

from core_apps.iam.exceptions import (
    AccountLockedException,
    InactiveAccountException,
    InvalidCredentialException,
)
from core_apps.users.models import User
from django.conf import settings
from django.utils import timezone


class LoginService:
    MAX_FAILED_LOGIN_ATTEMPTS = int(getattr(settings, "MAX_FAILED_LOGIN_ATTEMPTS", 5))
    ACCOUNT_LOCKED_UNTIL_HOURS = int(getattr(settings, "ACCOUNT_LOCKED_UNTIL_HOURS", 24))

    @classmethod
    def validate_login_attempt(cls, user: User, password: str) -> None:
        if not user.check_password(password):
            cls._private_handle_failed_login_attempts(user)
            raise InvalidCredentialException()

        if user.account_status == User.AccountStatus.INACTIVE:
            raise InactiveAccountException()

        if user.is_locked:
            locked_until_str = user.locked_until.strftime("%Y-%m-%d %H:%M:%S")
            raise AccountLockedException(locked_until=locked_until_str)

        cls._private_reset_failed_login_attempts(user)

    @classmethod
    def _private_handle_failed_login_attempts(cls, user: User):
        user.failed_login_attempts += 1

        if user.failed_login_attempts >= cls.MAX_FAILED_LOGIN_ATTEMPTS:
            user.account_status = User.AccountStatus.LOCKED
            user.locked_until = timezone.now() + timedelta(hours=cls.ACCOUNT_LOCKED_UNTIL_HOURS)

        user.save(update_fields=["account_status", "locked_until", "failed_login_attempts", "updated_at"])

    @classmethod
    def _private_reset_failed_login_attempts(cls, user: User):
        user.failed_login_attempts = 0
        user.locked_until = None
        user.account_status = User.AccountStatus.ACTIVE
        user.save(update_fields=["account_status", "locked_until", "failed_login_attempts", "updated_at"])
