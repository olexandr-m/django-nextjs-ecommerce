from core_apps.common.responses import success
from core_apps.iam.emails.send_otp_email import send_otp_email
from core_apps.iam.serializers.login_serializer import LoginSerializer
from core_apps.iam.services.login_service import LoginService
from core_apps.iam.services.otp_service import OtpService
from core_apps.iam.services.pending_token_service import PendingTokenService
from core_apps.iam.throttles.auth_attempt_throttle import (
    AuthAttemptsDayThrottle,
    AuthAttemptsHourThrottle,
    AuthAttemptsMinuteEmailThrottle,
    AuthAttemptsMinuteIPThrottle,
)
from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils.translation import gettext as _
from documentation.iam.schemas.login_schema import login_schema
from drf_spectacular.utils import extend_schema
from loguru import logger
from rest_framework import permissions, status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

User = get_user_model()


@extend_schema(**login_schema)
class LoginView(APIView):
    permission_classes = (permissions.AllowAny,)
    throttle_classes = (
        AuthAttemptsDayThrottle,
        AuthAttemptsHourThrottle,
        AuthAttemptsMinuteEmailThrottle,
        AuthAttemptsMinuteIPThrottle,
    )

    def post(self, request: Request) -> Response:
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        assert isinstance(serializer.validated_data, dict)

        user = serializer.validated_data["user"]
        password = serializer.validated_data["password"]

        LoginService.validate_login_attempt(user, password)

        with transaction.atomic():
            pending_token = PendingTokenService.create(user.id, "login_token")
            otp, expiry_time = OtpService.generate_otp(user)

            transaction.on_commit(lambda: send_otp_email(user, otp_code=otp, otp_expiry=expiry_time))

        logger.info(f"OTP sent to {user.email}")

        return success(
            data={"pending_token": pending_token},
            message=_("OTP has been sent to your email. Please check your inbox to continue."),
            status_code=status.HTTP_200_OK,
        )
