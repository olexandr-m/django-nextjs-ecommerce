from drf_spectacular.utils import OpenApiExample

example_resend_otp_success = OpenApiExample(
    "ResendOtpSuccess",
    value={
        "status": 200,
        "message": "OTP has been sent to your email. Please check your inbox to continue.",
    },
    response_only=True,
)

example_inactive_account_error = OpenApiExample(
    "InactiveAccountError",
    value={
        "status": 403,
        "message": "Your account is not active yet. Please check your email to activate it.",
    },
    response_only=True,
)

example_user_not_found_error = OpenApiExample(
    "InvalidCredentialError",
    value={
        "status": 404,
        "message": "User not found.",
    },
    response_only=True,
)

example_account_locked_error = OpenApiExample(
    "AccountLockedError",
    value={
        "status": 423,
        "message": "Your account has been locked until 2001-01-01 01:01:01. Please contact support or try again later.",
    },
    response_only=True,
)
