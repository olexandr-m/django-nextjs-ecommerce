from drf_spectacular.utils import OpenApiExample

example_resend_activation_success = OpenApiExample(
    "ResendActivationSuccess",
    value={
        "status": 200,
        "message": "If an account is associated with this email and requires activation, an email has been sent. Please check your inbox.",
    },
    response_only=True,
)
