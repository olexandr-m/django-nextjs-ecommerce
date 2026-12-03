from datetime import datetime

from core_apps.users.models import User
from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils import formats, timezone
from django.utils.html import strip_tags
from django.utils.translation import gettext_lazy as _
from loguru import logger


def send_otp_email(user: User, otp_code: str, otp_expiry: datetime) -> None:
    subject = _("Your One-Time Password (OTP).")
    from_email = settings.DEFAULT_FROM_EMAIL
    recipient_list = [user.email]

    formatted_expiry = formats.date_format(timezone.localtime(otp_expiry), "DATETIME_FORMAT")

    context = {
        "username": user.username,
        "otp_code": otp_code,
        "otp_expiry_time": formatted_expiry,
        "site_name": settings.SITE_NAME,
    }
    html_email = render_to_string("emails/auth/otp_email.html", context)
    plain_email = strip_tags(html_email)
    email = EmailMultiAlternatives(subject, plain_email, from_email, recipient_list)
    email.attach_alternative(html_email, "text/html")
    try:
        email.send()
        logger.info(f"OTP email sent successfully to: {user.email}")
    except Exception as e:  # noqa: BLE001
        logger.error(f"Failed to send OTP email to {user.email}: Error: {e}")
