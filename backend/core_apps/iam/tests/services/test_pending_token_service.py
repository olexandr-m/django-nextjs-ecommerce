from unittest.mock import patch

import pytest
from core_apps.iam.services.pending_token_service import PendingTokenService
from django.core.cache import cache

pytestmark = pytest.mark.django_db


@patch("secrets.token_urlsafe", return_value="test_pending_token")
def test_create_returns_token(mocked_toke):
    user_id = "test_user_id"
    context = "test_context"

    token = PendingTokenService.create(user_id, context)

    assert token == "test_pending_token"


@pytest.mark.django_db(transaction=True)
def test_create_stores_token_in_cache():
    user_id = "test_user_id"
    context = "test_context"

    token = PendingTokenService.create(user_id, context)

    cache_key = f"pending:{context}:{token}"
    assert cache.get(cache_key) == user_id


@pytest.mark.django_db(transaction=True)
@patch("django.core.cache.cache.set")
def test_create_stores_token_in_cache_with_default_ttl(mock_cache_set):
    user_id = "test_user_id"
    context = "test_context"

    token = PendingTokenService.create(user_id, context)

    expected_key = f"pending:{context}:{token}"
    default_ttl = PendingTokenService.DEFAULT_TTL

    mock_cache_set.assert_called_once_with(expected_key, user_id, timeout=default_ttl)


@pytest.mark.django_db(transaction=True)
@patch("django.core.cache.cache.set")
def test_create_stores_token_in_cache_with_custom_ttl(mock_cache_set):
    user_id = "test_user_id"
    context = "test_context"
    custom_ttl = 600

    token = PendingTokenService.create(user_id, context, custom_ttl)

    expected_key = f"pending:{context}:{token}"

    mock_cache_set.assert_called_once_with(expected_key, user_id, timeout=custom_ttl)


def test_verify_returns_user_id_on_success():
    context = "test_context"
    token = "test_pending_token"
    cache_key = f"pending:{context}:{token}"

    cache.set(cache_key, "test_user_id", timeout=300)
    user_id = PendingTokenService.verify(token, context)

    assert user_id == "test_user_id"


def test_verify_removes_data_from_cache_on_success():
    context = "test_context"
    token = "test_pending_token"
    cache_key = f"pending:{context}:{token}"

    cache.set(cache_key, "test_user_id", timeout=300)
    PendingTokenService.verify(token, context)

    assert cache.get(cache_key) is None


def test_verify_returns_none_if_cache_not_found():
    context = "test_context"
    token = "test_pending_token"

    result = PendingTokenService.verify(token, context)
    assert result is None


def test_remove_successfully_purges_token_from_cache():
    context = "test_context"
    token = "test_pending_token"
    user_id = "test_user_id"
    cache_key = f"pending:{context}:{token}"

    cache.set(cache_key, user_id, timeout=300)
    assert cache.get(cache_key) == user_id

    is_deleted = PendingTokenService.remove(token, context)

    assert is_deleted is True
    assert cache.get(cache_key) is None


def test_remove_non_existent_token_returns_false():
    is_deleted = PendingTokenService.remove("missing_token", "test_context")

    assert is_deleted is False


def test_make_key_returns_correct_format():
    key = PendingTokenService._make_key("context", "pending_token")
    assert key == "pending:context:pending_token"
