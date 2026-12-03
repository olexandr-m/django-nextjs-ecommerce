from datetime import timedelta
from typing import Any

import pytest
from core_apps.iam.emails.send_otp_email import send_otp_email
from django.conf import settings
from django.core import mail
from django.utils import formats, timezone
from freezegun import freeze_time

pytestmark = pytest.mark.django_db


def test_it_sends_email(user):
    otp_code = "123456"
    otp_expiry = timezone.now() + timedelta(minutes=5)
    send_otp_email(user=user, otp_code=otp_code, otp_expiry=otp_expiry)

    assert len(mail.outbox) == 1


def test_it_sends_email_with_correct_subject_from_to_data(user):
    otp_code = "123456"
    otp_expiry = timezone.now() + timedelta(minutes=5)

    send_otp_email(user=user, otp_code=otp_code, otp_expiry=otp_expiry)

    email = mail.outbox[0]

    assert email.subject == "Your One-Time Password (OTP)."
    assert email.from_email == "E-commerce <noreply@e-commerce.com>"
    assert email.to == [user.email]


@freeze_time("2001-01-01 01:01:01")
def test_it_sends_email_with_correct_context(user):
    otp_code = "123456"
    otp_expiry = timezone.now() + timedelta(minutes=5)
    expiry_time = formats.date_format(timezone.localtime(otp_expiry), "DATETIME_FORMAT")

    send_otp_email(user=user, otp_code=otp_code, otp_expiry=otp_expiry)

    email = mail.outbox[0]
    html_content: Any = email.alternatives[0][0]  # type: ignore

    assert user.username in html_content
    assert otp_code in html_content
    assert expiry_time in html_content
    assert settings.SITE_NAME in html_content
