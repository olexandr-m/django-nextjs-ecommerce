from datetime import UTC, datetime

import pytest
from core_apps.iam.exceptions import JwtTokenInvalidException
from core_apps.iam.services.jwt_cache_service import JwtCacheService
from core_apps.iam.services.jwt_token_service import JwtTokenService
from django_redis import get_redis_connection
from freezegun import freeze_time
from rest_framework_simplejwt.tokens import RefreshToken

pytestmark = pytest.mark.django_db


@pytest.fixture()
def redis():
    return get_redis_connection("default")


@pytest.fixture()
def refresh_token(user):
    refresh = RefreshToken.for_user(user)
    refresh["token_version"] = user.token_version

    JwtCacheService.store_refresh_token(user.id, refresh["jti"], int(refresh["exp"]))
    JwtCacheService.set_user_token_version(user.id, user.token_version)

    return refresh


@freeze_time("2001-01-01 01:01:01")
def test_create_refresh_token(user):
    refresh_token = JwtTokenService._create_refresh_token(user.id, user.token_version)
    payload = refresh_token.payload
    expected_exp = int((datetime.now(UTC) + JwtTokenService.REFRESH_TOKEN_LIFETIME).timestamp())

    assert payload["user_id"] == str(user.id)
    assert payload["token_type"] == "refresh"
    assert payload["token_version"] == user.token_version
    assert len(payload["jti"]) == 32
    assert payload["exp"] == expected_exp


def test_verify_access_token_success_returns_user_id(user):
    access = RefreshToken.for_user(user).access_token
    access["token_version"] = user.token_version

    JwtCacheService.set_user_token_version(user.id, user.token_version)
    user_id = JwtTokenService.verify_access_token(str(access))

    assert str(user.id) == user_id


def test_verify_access_token_when_token_type_not_access(user):
    access = RefreshToken.for_user(user).access_token
    access["token_type"] = "refresh"

    with pytest.raises(JwtTokenInvalidException):
        JwtTokenService.verify_access_token(str(access))


def test_verify_access_token_when_user_token_version_is_none(user):
    access = RefreshToken.for_user(user).access_token
    access["token_version"] = None

    with pytest.raises(JwtTokenInvalidException):
        JwtTokenService.verify_access_token(str(access))


def test_verify_access_token_when_user_token_version_is_wrong(user):
    access = RefreshToken.for_user(user).access_token
    access["token_version"] = user.token_version + 1

    JwtCacheService.set_user_token_version(user.id, user.token_version)

    with pytest.raises(JwtTokenInvalidException):
        JwtTokenService.verify_access_token(str(access))


def test_verify_refresh_token_success(user, refresh_token):
    [refresh, user_token_version] = JwtTokenService.verify_refresh_token(str(refresh_token))

    assert isinstance(refresh, RefreshToken)
    assert user_token_version == user.token_version


def test_verify_refresh_token_does_not_consume_refresh_token(redis, user, refresh_token):
    key = JwtCacheService._refresh_token_cache_key(user.id, refresh_token["jti"])
    assert redis.exists(key) == 1

    JwtTokenService.verify_refresh_token(str(refresh_token))

    assert redis.exists(key) == 1


def test_verify_refresh_token_with_invalid_token():
    with pytest.raises(JwtTokenInvalidException):
        JwtTokenService.verify_refresh_token("wrong-token")


def test_verify_refresh_token_when_token_type_not_refresh(refresh_token):
    refresh_token["token_type"] = "access"

    with pytest.raises(JwtTokenInvalidException):
        JwtTokenService.verify_refresh_token(str(refresh_token))


def test_verify_refresh_token_when_user_id_is_none(refresh_token):
    refresh_token["user_id"] = None

    with pytest.raises(JwtTokenInvalidException):
        JwtTokenService.verify_refresh_token(str(refresh_token))


def test_verify_refresh_token_with_invalid_user_id(refresh_token):
    refresh_token["user_id"] = "wrong_id"

    with pytest.raises(JwtTokenInvalidException):
        JwtTokenService.verify_refresh_token(str(refresh_token))


def test_verify_refresh_token_with_invalid_jti(refresh_token):
    refresh_token["jti"] = "wrong_jti"

    with pytest.raises(JwtTokenInvalidException):
        JwtTokenService.verify_refresh_token(str(refresh_token))


def test_verify_refresh_token_when_jti_is_none(refresh_token):
    refresh_token["jti"] = None

    with pytest.raises(JwtTokenInvalidException):
        JwtTokenService.verify_refresh_token(str(refresh_token))


def test_verify_refresh_token_with_invalid_token_version(user, refresh_token):
    refresh_token["token_version"] = user.token_version + 1

    with pytest.raises(JwtTokenInvalidException):
        JwtTokenService.verify_refresh_token(str(refresh_token))


def test_verify_refresh_token_when_user_token_version_is_none(user, refresh_token):
    JwtCacheService.delete_user_token_version(user.id)

    with pytest.raises(JwtTokenInvalidException):
        JwtTokenService.verify_refresh_token(str(refresh_token))


def test_set_tokens_returns_access_and_refresh_tokens(user):
    [access_token, refresh_token] = JwtTokenService.set_tokens(user)

    assert isinstance(refresh_token, str)
    assert isinstance(access_token, str)


def test_set_tokens_store_version_for_both_tokens(user):
    [_, refresh_token] = JwtTokenService.set_tokens(user)

    refresh = RefreshToken(refresh_token)  # type: ignore[arg-type]
    access = refresh.access_token

    assert refresh["token_version"] == user.token_version
    assert access["token_version"] == user.token_version


def test_set_tokens_store_refresh_token_in_cache(redis, user):
    [_, refresh_token] = JwtTokenService.set_tokens(user)

    refresh = RefreshToken(refresh_token)  # type: ignore[arg-type]
    key = JwtCacheService._refresh_token_cache_key(user.id, refresh["jti"])

    assert redis.exists(key) == 1


def test_set_tokens_store_token_version_in_cache(user):
    JwtTokenService.set_tokens(user)

    assert JwtCacheService.get_user_token_version(user.id) == user.token_version


def test_refresh_tokens_returns_new_access_and_refresh_tokens(user, refresh_token):
    [new_access, new_refresh] = JwtTokenService.refresh_tokens(refresh_token, user.token_version)

    assert isinstance(new_refresh, str)
    assert isinstance(new_access, str)


def test_refresh_tokens_store_version_for_both_tokens(user, refresh_token):
    [_, new_refresh] = JwtTokenService.refresh_tokens(refresh_token, user.token_version)

    refresh = RefreshToken(new_refresh)  # type: ignore[arg-type]
    access = refresh.access_token

    assert refresh["token_version"] == user.token_version
    assert access["token_version"] == user.token_version


def test_refresh_tokens_store_refresh_token_in_cache(redis, user, refresh_token):
    [_, new_refresh] = JwtTokenService.refresh_tokens(refresh_token, user.token_version)

    refresh = RefreshToken(new_refresh)  # type: ignore[arg-type]
    key = JwtCacheService._refresh_token_cache_key(user.id, refresh["jti"])

    assert redis.exists(key) == 1


def test_refresh_tokens_deletes_old_refresh_token_from_cache(redis, user, refresh_token):
    old_key = JwtCacheService._refresh_token_cache_key(user.id, refresh_token["jti"])
    assert redis.exists(old_key) == 1

    JwtTokenService.refresh_tokens(refresh_token, user.token_version)

    assert redis.exists(old_key) == 0


def test_refresh_tokens_with_missing_old_refresh_token_raises(user, refresh_token):
    JwtCacheService.delete_refresh_token(user.id, refresh_token["jti"])

    with pytest.raises(JwtTokenInvalidException):
        JwtTokenService.refresh_tokens(refresh_token, user.token_version)
