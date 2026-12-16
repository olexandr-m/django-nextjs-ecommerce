import time
import uuid

from django_redis import get_redis_connection

cache = get_redis_connection("default")


class JwtCacheService:
    @staticmethod
    def _refresh_token_cache_key(user_id: uuid.UUID, jti: str) -> str:
        return f"refresh:{user_id}:{jti}"

    @staticmethod
    def _token_version_cache_key(user_id: uuid.UUID) -> str:
        return f"user:{user_id}:token_version"

    @staticmethod
    def store_refresh_token(user_id: uuid.UUID, jti: str, exp: int):
        key = JwtCacheService._refresh_token_cache_key(user_id, jti)
        ttl = max(exp - int(time.time()), 0)
        cache.set(key, 1, ex=ttl)

    @staticmethod
    def has_refresh_token(user_id: uuid.UUID, jti: str) -> bool:
        key = JwtCacheService._refresh_token_cache_key(user_id, jti)
        return bool(cache.exists(key))

    @staticmethod
    def rotate_refresh_token(user_id: uuid.UUID, old_jti: str, new_jti: str, exp: int) -> bool:
        lock_key = f"refresh-lock:{user_id}:{old_jti}"
        old_key = JwtCacheService._refresh_token_cache_key(user_id, old_jti)
        new_key = JwtCacheService._refresh_token_cache_key(user_id, new_jti)
        ttl = max(exp - int(time.time()), 0)

        try:
            with cache.lock(lock_key, timeout=5, blocking_timeout=3):
                if not cache.exists(old_key):
                    return False

                cache.set(new_key, 1, ex=ttl)
                cache.delete(old_key)

                return True
        except Exception:  # noqa: BLE001
            return False

    @staticmethod
    def delete_refresh_token(user_id: uuid.UUID, jti: str) -> None:
        key = JwtCacheService._refresh_token_cache_key(user_id, jti)
        cache.delete(key)

    @staticmethod
    def delete_all_refresh_tokens(user_id: uuid.UUID) -> None:
        for key in cache.scan_iter(f"refresh:{user_id}:*"):
            cache.delete(key)

    @staticmethod
    def set_user_token_version(user_id: uuid.UUID, token_version: int):
        key = JwtCacheService._token_version_cache_key(user_id)
        cache.set(key, token_version)

    @staticmethod
    def get_user_token_version(user_id: uuid.UUID) -> int | None:
        key = JwtCacheService._token_version_cache_key(user_id)
        value = cache.get(key)
        if value is None:
            return None
        return int(value)

    @staticmethod
    def increment_user_token_version(user_id: uuid.UUID) -> int:
        key = JwtCacheService._token_version_cache_key(user_id)
        new_version = cache.incr(key)
        return new_version

    @staticmethod
    def delete_user_token_version(user_id: uuid.UUID) -> None:
        key = JwtCacheService._token_version_cache_key(user_id)
        cache.delete(key)
