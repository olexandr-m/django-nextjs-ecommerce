import uuid
from datetime import UTC, datetime

from core_apps.iam.exceptions import JwtTokenInvalidException
from core_apps.iam.services.jwt_cache_service import JwtCacheService
from core_apps.users.models import User
from django.conf import settings
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.tokens import RefreshToken


class JwtTokenService:
    REFRESH_TOKEN_LIFETIME = settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"]

    @staticmethod
    def _create_refresh_token(user_id: uuid.UUID, token_version: int) -> RefreshToken:
        lifetime = JwtTokenService.REFRESH_TOKEN_LIFETIME
        exp_ts = int((datetime.now(UTC) + lifetime).timestamp())

        refresh = RefreshToken()
        refresh.payload = {
            "user_id": str(user_id),
            "token_type": "refresh",
            "token_version": token_version,
            "jti": uuid.uuid4().hex,
            "exp": exp_ts,
        }
        return refresh

    @staticmethod
    def verify_access_token(token: str) -> str:

        authenticator = JWTAuthentication()
        try:
            validated = authenticator.get_validated_token(token.encode("utf-8"))
        except (InvalidToken, TokenError):
            raise JwtTokenInvalidException()

        user_id = validated.get("user_id")
        user_token_version = JwtCacheService.get_user_token_version(user_id)

        if user_token_version is None or int(validated.get("token_version")) != user_token_version:
            raise JwtTokenInvalidException()

        return user_id

    @staticmethod
    def verify_refresh_token(token: str) -> tuple[RefreshToken, int]:
        try:
            refresh = RefreshToken(token)  # type: ignore[arg-type]
        except (InvalidToken, TokenError):
            raise JwtTokenInvalidException()

        user_id = refresh.get("user_id")
        jti = refresh.get("jti")

        if not user_id or not jti or not JwtCacheService.has_refresh_token(user_id, jti):
            raise JwtTokenInvalidException()

        try:
            token_version = int(refresh["token_version"])
        except (KeyError, TypeError, ValueError):
            token_version = None

        user_token_version = JwtCacheService.get_user_token_version(user_id)

        if user_token_version is None or token_version != user_token_version:
            raise JwtTokenInvalidException()

        return refresh, user_token_version

    @staticmethod
    def set_tokens(user: User) -> tuple[str, str]:
        exp = int((datetime.now(UTC) + JwtTokenService.REFRESH_TOKEN_LIFETIME).timestamp())

        refresh = RefreshToken.for_user(user)
        access = refresh.access_token

        refresh["token_version"] = user.token_version
        access["token_version"] = user.token_version

        jti = refresh["jti"]
        JwtCacheService.store_refresh_token(user.id, jti, exp)
        JwtCacheService.set_user_token_version(user.id, user.token_version)

        return str(access), str(refresh)

    @staticmethod
    def refresh_tokens(refresh_token: RefreshToken, token_version: int) -> tuple[str, str]:
        old_jti = refresh_token["jti"]
        user_id = uuid.UUID(refresh_token["user_id"])

        new_refresh = JwtTokenService._create_refresh_token(user_id, token_version)
        new_access = new_refresh.access_token
        new_access["token_version"] = token_version

        exp = int(new_refresh["exp"])
        new_jti = new_refresh["jti"]

        rotated = JwtCacheService.rotate_refresh_token(
            user_id,
            old_jti,
            new_jti,
            exp,
        )

        if not rotated:
            raise JwtTokenInvalidException()

        return str(new_access), str(new_refresh)
