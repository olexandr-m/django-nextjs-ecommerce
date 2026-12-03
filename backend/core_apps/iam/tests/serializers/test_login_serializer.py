import pytest
from core_apps.iam.exceptions import InvalidCredentialException
from core_apps.iam.serializers.login_serializer import LoginSerializer
from core_apps.users.models import User
from core_apps.users.tests.factories import UserFactory

pytestmark = pytest.mark.django_db


@pytest.fixture
def user():
    return UserFactory.create(
        email="test@example.com",
        password="Password123!",
        account_status=User.AccountStatus.ACTIVE,
    )


@pytest.fixture
def valid_data():
    return {"email": "test@example.com", "password": "Password123!"}


def test_valid_data_passes(user, valid_data):
    serializer = LoginSerializer(data=valid_data)

    assert serializer.is_valid()


def test_missing_required_fields():
    serializer = LoginSerializer(data={})

    assert not serializer.is_valid()

    for field in ("email", "password"):
        assert field in serializer.errors


def test_validate_email_normalizes(user, valid_data):
    input_email = " TeSt@ExamPLE.Com "
    input_data = {**valid_data, "email": input_email}
    expected_email = "test@example.com"

    serializer = LoginSerializer(data=input_data)

    assert serializer.is_valid(raise_exception=True)
    serialized_data = serializer.validated_data
    assert isinstance(serialized_data, dict)

    assert serialized_data["email"] == expected_email


def test_password_length_less_then_8_symbols(valid_data):
    invalid_data = {**valid_data, "password": 123}
    serializer = LoginSerializer(data=invalid_data)

    assert not serializer.is_valid()
    assert isinstance(serializer.errors, dict)
    assert "password" in serializer.errors
    assert serializer.errors["password"][0] == "Ensure this field has at least 8 characters."


def test_not_existing_email_raises_invalid_credential_exception(valid_data):
    invalid_data = {**valid_data, "email": "not_existing@email.com"}
    serializer = LoginSerializer(data=invalid_data)

    with pytest.raises(InvalidCredentialException) as exc:
        serializer.is_valid(raise_exception=True)

    assert str(exc.value) == "The email or password you entered is incorrect."


def test_wrong_email_password_combination_passes(user, valid_data):
    invalid_data = {**valid_data, "password": "wrong_password"}
    serializer = LoginSerializer(data=invalid_data)

    assert serializer.is_valid(raise_exception=True)


def test_user_is_in_validated_data(user, valid_data):
    serializer = LoginSerializer(data=valid_data)

    assert serializer.is_valid(raise_exception=True)
    serialized_data = serializer.validated_data
    assert isinstance(serialized_data, dict)

    assert "user" in serialized_data
    assert serialized_data["user"] == user


def test_serializer_output_fields(user, valid_data):
    expected_fields = {"email", "password", "user"}

    serializer = LoginSerializer(data=valid_data)
    serializer.is_valid()
    serialized_data = serializer.validated_data
    assert isinstance(serialized_data, dict)

    assert set(serialized_data.keys()) == expected_fields
