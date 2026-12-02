from drf_spectacular.utils import OpenApiResponse, inline_serializer
from rest_framework import serializers

from documentation.common.responses import (
    SERVER_ERROR_RESPONSE,
    TOO_MANY_REQUESTS_RESPONSE,
    VALIDATION_ERROR_RESPONSE,
)
from documentation.common.serializers import SuccessSerializer
from documentation.iam.examples.resend_activation_examples import (
    example_resend_activation_success,
)

ResendActivationInlineSchema = inline_serializer(
    name="ResendActivationRequest",
    fields={
        "email": serializers.EmailField(default="example@email.com"),
    },
)

resend_activation_schema = {
    "auth": [],
    "request": ResendActivationInlineSchema,
    "responses": {
        200: OpenApiResponse(
            description="Activation resent successfully",
            response=SuccessSerializer,
            examples=[example_resend_activation_success],
        ),
        400: VALIDATION_ERROR_RESPONSE,
        429: TOO_MANY_REQUESTS_RESPONSE,
        500: SERVER_ERROR_RESPONSE,
    },
    "tags": ["auth"],
    "operation_id": "auth.resend_activation",
    "summary": "Resend activation email.",
}
