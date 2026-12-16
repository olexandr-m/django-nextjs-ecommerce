from drf_spectacular.utils import OpenApiResponse, inline_serializer
from rest_framework import serializers

from documentation.common.responses import (
    SERVER_ERROR_RESPONSE,
    TOO_MANY_REQUESTS_RESPONSE,
    VALIDATION_ERROR_RESPONSE,
)
from documentation.common.serializers import ErrorSerializer, SuccessSerializer
from documentation.iam.examples.resend_otp_examples import (
    example_account_locked_error,
    example_inactive_account_error,
    example_resend_otp_success,
    example_user_not_found_error,
)

ResendOtpInlineSchema = inline_serializer(
    name="ResendOtpRequest",
    fields={
        "pending_token": serializers.CharField(default="example_pending_token"),
    },
)

resend_otp_schema = {
    "auth": [],
    "request": ResendOtpInlineSchema,
    "responses": {
        200: OpenApiResponse(
            description="OTP has been sent to email.",
            response=SuccessSerializer,
            examples=[example_resend_otp_success],
        ),
        400: VALIDATION_ERROR_RESPONSE,
        403: OpenApiResponse(
            description="Account is not active yet.",
            response=ErrorSerializer,
            examples=[example_inactive_account_error],
        ),
        404: OpenApiResponse(
            description="User not found.",
            response=ErrorSerializer,
            examples=[example_user_not_found_error],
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
    "operation_id": "auth.resend_otp",
    "summary": "Resend otp to email.",
}
