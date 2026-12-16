import pytest
from core_apps.iam.serializers.resend_otp_serializer import ResendOtpSerializer

pytestmark = pytest.mark.django_db


@pytest.fixture
def valid_data():
    return {
        "pending_token": "test_token",
    }


def test_missing_required_fields():
    serializer = ResendOtpSerializer(data={})

    assert not serializer.is_valid()

    for field in ("pending_token",):
        assert field in serializer.errors


def test_valid_data_passes(valid_data):
    serializer = ResendOtpSerializer(data=valid_data)

    assert serializer.is_valid()


def test_validate_pending_token_invalid(valid_data):
    invalid_data = {**valid_data, "pending_token": {}}

    serializer = ResendOtpSerializer(data=invalid_data)

    assert not serializer.is_valid()
    assert isinstance(serializer.errors, dict)
    assert "pending_token" in serializer.errors
    assert serializer.errors["pending_token"][0] == "Not a valid string."


def test_serializer_output_fields(valid_data):
    expected_fields = {"pending_token"}

    serializer = ResendOtpSerializer(data=valid_data)
    serializer.is_valid()
    serialized_data = serializer.validated_data
    assert isinstance(serialized_data, dict)

    assert set(serialized_data.keys()) == expected_fields
