from drf_spectacular.utils import OpenApiResponse, inline_serializer
from rest_framework import serializers

from documentation.common.responses import (
    SERVER_ERROR_RESPONSE,
    TOO_MANY_REQUESTS_RESPONSE,
    VALIDATION_ERROR_RESPONSE,
)
from documentation.common.serializers import ErrorSerializer, SuccessSerializer
from documentation.iam.examples.login_examples import (
    example_account_locked_error,
    example_inactive_account_error,
    example_invalid_credentials_error,
    example_login_success,
)

LoginInlineSchema = inline_serializer(
    name="LoginRequest",
    fields={
        "email": serializers.EmailField(default="user@example.com"),
        "password": serializers.CharField(default="Password123!"),
    },
)

login_schema = {
    "auth": [],
    "request": LoginInlineSchema,
    "responses": {
        200: OpenApiResponse(
            description="Login successful. OTP has been sent to email.",
            response=SuccessSerializer,
            examples=[example_login_success],
        ),
        400: VALIDATION_ERROR_RESPONSE,
        401: OpenApiResponse(
            description="Incorrect email or password.",
            response=ErrorSerializer,
            examples=[example_invalid_credentials_error],
        ),
        403: OpenApiResponse(
            description="Account is not active yet.",
            response=ErrorSerializer,
            examples=[example_inactive_account_error],
        ),
        423: OpenApiResponse(
            description="Account locked.",
            response=ErrorSerializer,
            examples=[example_account_locked_error],
        ),
        429: TOO_MANY_REQUESTS_RESPONSE,
        500: SERVER_ERROR_RESPONSE,
    },
    "tags": ["auth"],
    "operation_id": "auth.login",
    "summary": "Send OTP to users email.",
}
