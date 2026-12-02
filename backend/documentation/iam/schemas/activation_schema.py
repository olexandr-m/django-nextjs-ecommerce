from drf_spectacular.utils import OpenApiResponse, inline_serializer
from rest_framework import serializers

from documentation.common.responses import (
    SERVER_ERROR_RESPONSE,
    TOO_MANY_REQUESTS_RESPONSE,
    VALIDATION_ERROR_RESPONSE,
)
from documentation.common.serializers import ErrorSerializer, SuccessSerializer
from documentation.iam.examples.activation_examples import (
    example_activation_success,
    example_invalid_activation_error,
)

ActivationInlineSchema = inline_serializer(
    name="ActivationRequest",
    fields={
        "uid": serializers.UUIDField(default="550e8400-e29b-41d4-a716-446655440000"),
        "token": serializers.CharField(default="activation_token"),
    },
)

activation_schema = {
    "auth": [],
    "request": ActivationInlineSchema,
    "responses": {
        200: OpenApiResponse(
            description="Successful activation",
            response=SuccessSerializer,
            examples=[example_activation_success],
        ),
        400: VALIDATION_ERROR_RESPONSE,
        422: OpenApiResponse(
            description="Activation failed",
            response=ErrorSerializer,
            examples=[example_invalid_activation_error],
        ),
        429: TOO_MANY_REQUESTS_RESPONSE,
        500: SERVER_ERROR_RESPONSE,
    },
    "tags": ["auth"],
    "operation_id": "auth.activation",
    "summary": "Activate account via email",
}
