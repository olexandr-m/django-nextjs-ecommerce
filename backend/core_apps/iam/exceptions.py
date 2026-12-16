from core_apps.common.exceptions.base import AppException
from django.utils.translation import gettext_lazy as _


class InvalidActivationException(AppException):
    status_code = 422
    default_detail = _("This activation link is no longer valid. Please log in or request a new link.")
    default_code = "invalid_activation"


class InvalidCredentialException(AppException):
    status_code = 401
    default_detail = _("The email or password you entered is incorrect.")
    default_code = "invalid_credential"


class InactiveAccountException(AppException):
    status_code = 403
    default_detail = _("Your account is not active yet. Please check your email to activate it.")
    default_code = "inactive_account"


class AccountLockedException(AppException):
    status_code = 423
    default_code = "account_locked"

    def __init__(self, locked_until: str | None = None):
        if locked_until:
            message_template = _(
                "Your account has been locked until %(locked_until)s. Please contact support or try again later."
            )
            message = message_template % {"locked_until": locked_until}
        else:
            message = _("Your account has been locked. Please contact support or try again later.")
        super().__init__(message=message)


class OtpExpiredException(AppException):
    status_code = 410
    default_detail = _("OTP has expired. Please try login again.")
    default_code = "otp_expired"


class InvalidOtpException(AppException):
    status_code = 401
    default_detail = _("Invalid OTP code.")
    default_code = "otp_invalid"


class JwtTokenInvalidException(AppException):
    status_code = 401
    default_detail = _("JWT token invalid.")
    default_code = "jwt_invalid"
