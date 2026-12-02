from django.urls import path

from .views.activation_view import ActivationView
from .views.registration_view import RegistrationView

urlpatterns = [
    path("register/", RegistrationView.as_view(), name="register"),
    path("activation/", ActivationView.as_view(), name="activation"),
]
