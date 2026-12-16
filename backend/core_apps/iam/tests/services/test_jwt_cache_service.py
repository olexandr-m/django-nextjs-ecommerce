import time
import uuid

import pytest
from core_apps.iam.services.jwt_cache_service import JwtCacheService
from django_redis import get_redis_connection
from freezegun import freeze_time


@pytest.fixture(autouse=True)
def redis():
    cache = get_redis_connection("default")
    return cache


@pytest.fixture()
def user_id():
    return uuid.uuid4()


@pytest.fixture()
def jti():
    return "jti-test"


@pytest.fixture()
def stored_key(user_id, jti):
    exp = int(time.time()) + 60
    JwtCacheService.store_refresh_token(user_id, jti, exp)
    key = JwtCacheService._refresh_token_cache_key(user_id, jti)
    return key


def test_cache_key_helper_function(user_id, jti):
    result = JwtCacheService._refresh_token_cache_key(user_id, jti)

    assert result == f"refresh:{user_id}:{jti}"


@freeze_time("2001-01-01 01:01:01")
def test_store_refresh_token_with_correct_key_and_ttl(redis, user_id, jti):
    exp = int(time.time()) + 60

    JwtCacheService.store_refresh_token(user_id, jti, exp)
    key = JwtCacheService._refresh_token_cache_key(user_id, jti)

    assert redis.exists(key) == 1
    assert redis.get(key) == b"1"
    ttl = redis.ttl(key)
    assert 59 <= ttl <= 60


def test_has_refresh_token_with_existing_token(user_id, jti, stored_key):
    assert JwtCacheService.has_refresh_token(user_id, jti) is True


def test_has_refresh_token_with_not_existing_token(user_id, jti):
    assert JwtCacheService.has_refresh_token(user_id, jti) is False


def test_rotate_refresh_token_with_existing_token(redis, user_id, jti, stored_key):
    exp = int(time.time()) + 60
    new_jti = "new-jti"
    new_key = JwtCacheService._refresh_token_cache_key(user_id, new_jti)

    assert JwtCacheService.rotate_refresh_token(user_id, jti, new_jti, exp) is True
    assert redis.exists(stored_key) == 0
    assert redis.exists(new_key) == 1


def test_rotate_refresh_token_with_not_existing_token(redis, user_id, jti):
    exp = int(time.time()) + 60
    new_jti = "new-jti"
    new_key = JwtCacheService._refresh_token_cache_key(user_id, new_jti)

    assert JwtCacheService.rotate_refresh_token(user_id, jti, new_jti, exp) is False
    assert redis.exists(new_key) == 0


def test_rotate_refresh_token_only_once(user_id, jti, stored_key):
    exp = int(time.time()) + 60

    assert JwtCacheService.rotate_refresh_token(user_id, jti, "new-jti", exp) is True
    assert JwtCacheService.rotate_refresh_token(user_id, jti, "another-new-jti", exp) is False


def test_delete_refresh_token(redis, user_id, jti, stored_key):
    assert redis.exists(stored_key) == 1

    JwtCacheService.delete_refresh_token(user_id, jti)

    assert redis.exists(stored_key) == 0


@freeze_time("2001-01-01 01:01:01")
def test_delete_all_refresh_tokens(redis, user_id, jti, stored_key):
    exp = int(time.time()) + 60
    new_jti = "new-jti"

    JwtCacheService.store_refresh_token(user_id, new_jti, exp)
    new_key = JwtCacheService._refresh_token_cache_key(user_id, new_jti)

    assert redis.exists(stored_key) == 1
    assert redis.exists(new_key) == 1

    JwtCacheService.delete_all_refresh_tokens(user_id)

    assert redis.exists(stored_key) == 0
    assert redis.exists(new_key) == 0


def test_set_user_token_version(redis, user_id):
    token_version = 1
    JwtCacheService.set_user_token_version(user_id, token_version)

    key = JwtCacheService._token_version_cache_key(user_id)

    assert redis.exists(key) == token_version


def test_get_user_token_version_when_there_is_stored_version(user_id):
    token_version = 1
    JwtCacheService.set_user_token_version(user_id, token_version)

    assert JwtCacheService.get_user_token_version(user_id) == token_version


def test_get_user_token_version_when_there_is_no_token_version(user_id):
    JwtCacheService.get_user_token_version(user_id)

    assert JwtCacheService.get_user_token_version(user_id) == None


def test_increment_user_token_version(user_id):
    token_version = 1
    JwtCacheService.set_user_token_version(user_id, token_version)

    assert JwtCacheService.increment_user_token_version(user_id) == (token_version + 1)


def test_delete_user_token_version(user_id):
    token_version = 1
    JwtCacheService.set_user_token_version(user_id, token_version)
    assert JwtCacheService.get_user_token_version(user_id) == token_version

    JwtCacheService.delete_user_token_version(user_id)

    assert JwtCacheService.get_user_token_version(user_id) == None
