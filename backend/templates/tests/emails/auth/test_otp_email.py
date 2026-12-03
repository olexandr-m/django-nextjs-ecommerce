from datetime import timedelta

from django.template.loader import render_to_string
from django.utils import timezone


def test_otp_email():
    expiry_time = timezone.now() + timedelta(minutes=5)
    formatted_expiry = expiry_time.strftime("%Y-%m-%d %H:%M")
    expected_string = f"This OTP will expire at <strong>{formatted_expiry}</strong>"

    context = {
        "username": "testuser",
        "otp_code": "123456",
        "otp_expiry_time": formatted_expiry,
        "site_name": "E-commerce",
    }
    html_content = render_to_string("emails/auth/otp_email.html", context)

    assert "Hello, testuser." in html_content
    assert "123456" in html_content
    assert expected_string in html_content
    assert "&copy; 2026 E-commerce. All rights reserved." in html_content
