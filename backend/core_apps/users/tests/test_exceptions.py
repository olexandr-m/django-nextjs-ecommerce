from core_apps.users.exceptions import UserNotFoundException
from django.utils.translation import gettext as _
from rest_framework import status


def test_user_not_found_exception():
    exc = UserNotFoundException()

    assert exc.status_code == status.HTTP_404_NOT_FOUND
    assert exc.detail == _("User not found.")
    assert exc.errors is None
