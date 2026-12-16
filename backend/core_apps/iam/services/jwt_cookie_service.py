import secrets
from datetime import UTC, datetime
from typing import Literal

from django.conf import settings
from django.http import HttpResponse

SameSitePolicy = Literal["Lax", "Strict", "None", False]


class JwtCookieService:
    ACCESS_COOKIE_NAME = settings.ACCESS_COOKIE_NAME
    REFRESH_COOKIE_NAME = settings.REFRESH_COOKIE_NAME
    CSRF_COOKIE_NAME = settings.CSRF_COOKIE_NAME
    LOGGED_IN_COOKIE_NAME = settings.LOGGED_IN_COOKIE_NAME

    ACCESS_TOKEN_LIFETIME = settings.SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"]
    REFRESH_TOKEN_LIFETIME = settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"]

    COOKIE_PATH = settings.COOKIE_PATH
    COOKIE_HTTPONLY = settings.COOKIE_HTTPONLY
    COOKIE_SAMESITE = settings.COOKIE_SAMESITE

    @staticmethod
    def _set_cookie(
        response: HttpResponse,
        name: str,
        value: str,
        *,
        max_age: int | None = None,
        expires=None,
        httponly: bool | None = None,
        secure: bool | None = None,
        samesite: SameSitePolicy | None = None,
        path: str | None = None,
    ):
        if httponly is None:
            httponly = JwtCookieService.COOKIE_HTTPONLY
        if secure is None:
            secure = not settings.DEBUG
        if samesite is None:
            samesite = JwtCookieService.COOKIE_SAMESITE
        if path is None:
            path = JwtCookieService.COOKIE_PATH

        response.set_cookie(
            key=name,
            value=value,
            max_age=max_age,
            expires=expires,
            httponly=JwtCookieService.COOKIE_HTTPONLY if httponly is None else httponly,
            secure=(not settings.DEBUG) if secure is None else secure,
            samesite=JwtCookieService.COOKIE_SAMESITE if samesite is None else samesite,
            path=JwtCookieService.COOKIE_PATH if path is None else path,
        )

    @staticmethod
    def set_auth_cookies(
        response: HttpResponse,
        access_token: str,
        refresh_token: str,
        csrf_token: str | None = None,
    ):
        csrf_token = csrf_token or secrets.token_hex(16)
        refresh_expires = datetime.now(UTC) + JwtCookieService.REFRESH_TOKEN_LIFETIME

        JwtCookieService._set_cookie(
            response,
            JwtCookieService.ACCESS_COOKIE_NAME,
            access_token,
            max_age=int(JwtCookieService.ACCESS_TOKEN_LIFETIME.total_seconds()),
            httponly=JwtCookieService.COOKIE_HTTPONLY,
        )

        JwtCookieService._set_cookie(
            response,
            JwtCookieService.REFRESH_COOKIE_NAME,
            refresh_token,
            expires=refresh_expires,
            httponly=JwtCookieService.COOKIE_HTTPONLY,
        )

        JwtCookieService._set_cookie(
            response,
            JwtCookieService.LOGGED_IN_COOKIE_NAME,
            "true",
            max_age=int(JwtCookieService.ACCESS_TOKEN_LIFETIME.total_seconds()),
            httponly=False,
        )

        JwtCookieService._set_cookie(
            response,
            JwtCookieService.CSRF_COOKIE_NAME,
            csrf_token,
            max_age=int(JwtCookieService.REFRESH_TOKEN_LIFETIME.total_seconds()),
            httponly=False,
        )

    @staticmethod
    def clear_all(response: HttpResponse):
        for name in [
            JwtCookieService.ACCESS_COOKIE_NAME,
            JwtCookieService.REFRESH_COOKIE_NAME,
            JwtCookieService.LOGGED_IN_COOKIE_NAME,
            JwtCookieService.CSRF_COOKIE_NAME,
        ]:
            response.delete_cookie(
                name,
                path=JwtCookieService.COOKIE_PATH,
            )
