from drf_spectacular.utils import OpenApiExample

example_activation_success = OpenApiExample(
    "ActivationSuccess",
    value={
        "status": 200,
        "message": "Your account has been successfully activated.",
    },
    response_only=True,
)

example_invalid_activation_error = OpenApiExample(
    "ConflictError",
    value={
        "status": 422,
        "message": "This activation link is no longer valid. Please log in or request a new link.",
    },
    response_only=True,
)
