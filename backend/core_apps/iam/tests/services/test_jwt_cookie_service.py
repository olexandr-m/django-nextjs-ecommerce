import pytest
from core_apps.iam.services.jwt_cookie_service import JwtCookieService
from django.conf import settings
from django.http import HttpResponse


@pytest.fixture(autouse=True)
def mock_settings():
    settings.DEBUG = False


def test_set_cookie_defaults():
    response = HttpResponse()

    JwtCookieService._set_cookie(response, name="test_cookie", value="abc123")

    cookie = response.cookies["test_cookie"]

    assert cookie.value == "abc123"
    assert cookie["httponly"] == JwtCookieService.COOKIE_HTTPONLY
    assert cookie["secure"] == True
    assert cookie["samesite"] == JwtCookieService.COOKIE_SAMESITE
    assert cookie["path"] == JwtCookieService.COOKIE_PATH


def test_set_cookie_custom_values():
    response = HttpResponse()

    JwtCookieService._set_cookie(
        response,
        name="custom",
        value="test",
        max_age=100,
        expires="Mon, 1 Jan 2025 00:00:00 GMT",
        httponly=False,
        secure=False,
        samesite="Lax",
        path="/custom-path/",
    )

    cookie = response.cookies["custom"]

    assert cookie.value == "test"
    assert cookie["max-age"] == 100
    assert cookie["expires"] == "Mon, 1 Jan 2025 00:00:00 GMT"
    assert cookie["httponly"] == ""
    assert cookie["secure"] == ""
    assert cookie["samesite"] == "Lax"
    assert cookie["path"] == "/custom-path/"


def test_set_auth_cookies_store_values_in_cookie():
    response = HttpResponse()

    JwtCookieService.set_auth_cookies(
        response,
        access_token="A",
        refresh_token="R",
        csrf_token="C",
    )

    access = response.cookies[JwtCookieService.ACCESS_COOKIE_NAME]
    assert access.value == "A"
    assert access["httponly"] == True

    refresh = response.cookies[JwtCookieService.REFRESH_COOKIE_NAME]
    assert refresh.value == "R"
    assert refresh["httponly"] == True
    assert refresh["expires"]

    logged = response.cookies[JwtCookieService.LOGGED_IN_COOKIE_NAME]
    assert logged.value == "true"
    assert logged["httponly"] == ""

    csrf_cookie = response.cookies[JwtCookieService.CSRF_COOKIE_NAME]
    assert csrf_cookie.value == "C"
    assert csrf_cookie["httponly"] == ""


def test_set_auth_cookies_generates_csrf_if_missing(mocker):
    response = HttpResponse()
    fake_hex = "test_csrf_token_hex_value"

    mocker.patch("secrets.token_hex", return_value=fake_hex)

    JwtCookieService.set_auth_cookies(
        response,
        access_token="A",
        refresh_token="R",
        csrf_token=None,
    )

    csrf_cookie = response.cookies[JwtCookieService.CSRF_COOKIE_NAME]
    assert csrf_cookie.value == fake_hex


def test_clear_all_deletes_all_cookies():
    response = HttpResponse()

    for name in [
        JwtCookieService.ACCESS_COOKIE_NAME,
        JwtCookieService.REFRESH_COOKIE_NAME,
        JwtCookieService.LOGGED_IN_COOKIE_NAME,
        JwtCookieService.CSRF_COOKIE_NAME,
    ]:
        response.set_cookie(name, "test")

    JwtCookieService.clear_all(response)

    for name in [
        JwtCookieService.ACCESS_COOKIE_NAME,
        JwtCookieService.REFRESH_COOKIE_NAME,
        JwtCookieService.LOGGED_IN_COOKIE_NAME,
        JwtCookieService.CSRF_COOKIE_NAME,
    ]:
        cookie = response.cookies[name]
        assert cookie["max-age"] == 0
        assert cookie["path"] == JwtCookieService.COOKIE_PATH
