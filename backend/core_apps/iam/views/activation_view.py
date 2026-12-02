from core_apps.common.responses import success
from core_apps.iam.exceptions import InvalidActivationException
from core_apps.iam.serializers.activation_serializer import ActivationSerializer
from core_apps.iam.services.activation_service import ActivationService
from core_apps.iam.throttles.auth_attempt_throttle import (
    AuthAttemptsDayThrottle,
    AuthAttemptsHourThrottle,
    AuthAttemptsMinuteEmailThrottle,
    AuthAttemptsMinuteIPThrottle,
)
from django.contrib.auth import get_user_model
from django.utils.translation import gettext as _
from documentation.iam.schemas.activation_schema import activation_schema
from drf_spectacular.utils import extend_schema
from loguru import logger
from rest_framework import permissions, status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

User = get_user_model()


@extend_schema(**activation_schema)
class ActivationView(APIView):
    permission_classes = (permissions.AllowAny,)
    throttle_classes = (
        AuthAttemptsDayThrottle,
        AuthAttemptsHourThrottle,
        AuthAttemptsMinuteEmailThrottle,
        AuthAttemptsMinuteIPThrottle,
    )

    def post(self, request: Request) -> Response:
        serializer = ActivationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        assert isinstance(serializer.validated_data, dict)

        user = serializer.validated_data["user"]
        token = serializer.validated_data["token"]

        if not ActivationService.verify_token(user=user, raw_token=token):
            logger.error(f"Invalid activation for user: {user.email}. Token: {token}")
            raise InvalidActivationException()

        ActivationService.activate_user(user)
        logger.info(f"User {user.email} has been successfully activated.")

        return success(
            message=_("Your account has been successfully activated."),
            status_code=status.HTTP_200_OK,
        )
