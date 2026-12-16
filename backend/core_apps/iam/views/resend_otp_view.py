from core_apps.common.responses import success
from core_apps.iam.emails.send_otp_email import send_otp_email
from core_apps.iam.serializers.resend_otp_serializer import ResendOtpSerializer
from core_apps.iam.services.otp_service import OtpService
from core_apps.iam.services.pending_token_service import PendingTokenService
from core_apps.iam.throttles.auth_attempt_throttle import (
    AuthAttemptsDayThrottle,
    AuthAttemptsHourThrottle,
    AuthAttemptsMinuteEmailThrottle,
    AuthAttemptsMinuteIPThrottle,
)
from core_apps.users.models import User
from django.db import transaction
from django.utils.translation import gettext as _
from documentation.iam.schemas.resend_otp_schema import resend_otp_schema
from drf_spectacular.utils import extend_schema
from loguru import logger
from rest_framework import permissions, status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView


@extend_schema(**resend_otp_schema)
class ResendOtpView(APIView):
    permission_classes = (permissions.AllowAny,)
    throttle_classes = (
        AuthAttemptsDayThrottle,
        AuthAttemptsHourThrottle,
        AuthAttemptsMinuteEmailThrottle,
        AuthAttemptsMinuteIPThrottle,
    )

    def post(self, request: Request) -> Response:
        serializer = ResendOtpSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        assert isinstance(serializer.validated_data, dict)

        token = serializer.validated_data["pending_token"]

        user_id = PendingTokenService.verify(token=token, context="login_token")
        user = User.objects.filter(id=user_id).first()
        OtpService.verify_user(user)
        assert user is not None

        with transaction.atomic():
            otp, expiry_time = OtpService.generate_otp(user)
            pending_token = PendingTokenService.create(user.id, "login_token")

            transaction.on_commit(lambda: send_otp_email(user, otp_code=otp, otp_expiry=expiry_time))

        logger.info(f"OTP resent to {user.email}")

        return success(
            data={"pending_token": pending_token},
            message=_("OTP has been sent to your email. Please check your inbox to continue."),
            status_code=status.HTTP_200_OK,
        )
