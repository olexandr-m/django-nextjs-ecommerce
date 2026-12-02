from core_apps.common.responses import success
from core_apps.iam.serializers.resend_activation_serializer import (
    ResendActivationSerializer,
)
from core_apps.iam.services.activation_service import ActivationService
from core_apps.iam.throttles.auth_attempt_throttle import (
    AuthAttemptsDayThrottle,
    AuthAttemptsHourThrottle,
    AuthAttemptsMinuteEmailThrottle,
    AuthAttemptsMinuteIPThrottle,
)
from django.contrib.auth import get_user_model
from django.utils.translation import gettext as _
from documentation.iam.schemas.resend_activation_schema import (
    resend_activation_schema,
)
from drf_spectacular.utils import extend_schema
from rest_framework import permissions, status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

User = get_user_model()


@extend_schema(**resend_activation_schema)
class ResendActivationView(APIView):
    permission_classes = (permissions.AllowAny,)
    throttle_classes = (
        AuthAttemptsDayThrottle,
        AuthAttemptsHourThrottle,
        AuthAttemptsMinuteEmailThrottle,
        AuthAttemptsMinuteIPThrottle,
    )

    def post(self, request: Request) -> Response:
        serializer = ResendActivationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        assert isinstance(serializer.validated_data, dict)

        email = serializer.validated_data["email"]
        ActivationService.handle_resend_request(email=email)

        return success(
            message=_(
                "If an account is associated with this email and requires activation, "
                "an email has been sent. Please check your inbox."
            ),
            status_code=status.HTTP_200_OK,
        )
