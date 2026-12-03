import secrets

from django.conf import settings
from django.core.cache import cache
from django.db import transaction


class PendingTokenService:
    DEFAULT_TTL = int(getattr(settings, "OTP_LIFETIME_IN_MINUTES", 5)) * 60

    @classmethod
    def create(cls, user_id: str, context: str, ttl: int | None = None) -> str:
        token = secrets.token_urlsafe(30)
        ttl = ttl or cls.DEFAULT_TTL

        cache_key = cls._make_key(context, token)

        transaction.on_commit(lambda: cache.set(cache_key, user_id, timeout=ttl))

        return token

    @classmethod
    def verify(cls, token: str, context: str) -> str | None:
        cache_key = cls._make_key(context, token)
        user_id = cache.get(cache_key)

        if user_id:
            cls.remove(token, context)

        return user_id

    @classmethod
    def remove(cls, token: str, context: str) -> bool:
        cache_key = cls._make_key(context, token)

        return cache.delete(cache_key)

    @staticmethod
    def _make_key(context: str, token: str) -> str:
        return f"pending:{context}:{token}"
