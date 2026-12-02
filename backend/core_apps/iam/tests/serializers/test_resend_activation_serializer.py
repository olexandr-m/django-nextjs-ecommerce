import pytest
from core_apps.iam.serializers.resend_activation_serializer import (
    ResendActivationSerializer,
)
from django.contrib.auth import get_user_model

User = get_user_model()

pytestmark = pytest.mark.django_db


@pytest.fixture
def valid_data():
    return {
        "email": "test@example.com",
    }


def test_missing_required_fields():
    serializer = ResendActivationSerializer(data={})

    assert not serializer.is_valid()

    for field in ("email",):
        assert field in serializer.errors


def test_valid_data_passes(valid_data):
    serializer = ResendActivationSerializer(data=valid_data)

    assert serializer.is_valid()


def test_validate_email_normalizes():
    input_email = " TeSt@ExamPLE.Com "
    expected_email = "test@example.com"

    serializer = ResendActivationSerializer(data={"email": input_email})

    assert serializer.is_valid(), serializer.errors
    serialized_data = serializer.validated_data
    assert isinstance(serialized_data, dict)

    assert serialized_data["email"] == expected_email


def test_validate_email_invalid(valid_data):
    invalid_data = {**valid_data, "email": "not-an-email"}

    serializer = ResendActivationSerializer(data=invalid_data)

    assert not serializer.is_valid()
    assert isinstance(serializer.errors, dict)
    assert "email" in serializer.errors
    assert serializer.errors["email"][0] == "Enter a valid email address."


def test_serializer_output_fields(valid_data):
    expected_fields = {"email"}

    serializer = ResendActivationSerializer(data=valid_data)
    serializer.is_valid()
    serialized_data = serializer.validated_data
    assert isinstance(serialized_data, dict)

    assert set(serialized_data.keys()) == expected_fields
