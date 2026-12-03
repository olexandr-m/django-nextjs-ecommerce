from core_apps.common.exceptions.not_found import NotFoundException
from django.utils.translation import gettext as _


class UserNotFoundException(NotFoundException):
    def __init__(self):
        super().__init__(_("User"))
