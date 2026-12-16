from django.urls import path

from .views.activation_view import ActivationView
from .views.login_view import LoginView
from .views.registration_view import RegistrationView
from .views.resend_activation_view import ResendActivationView
from .views.resend_otp_view import ResendOtpView

urlpatterns = [
    path("register/", RegistrationView.as_view(), name="register"),
    path("activation/", ActivationView.as_view(), name="activation"),
    path("resend-activation/", ResendActivationView.as_view(), name="resend_activation"),
    path("login/", LoginView.as_view(), name="login"),
    path("resend-otp/", ResendOtpView.as_view(), name="resend_otp"),
]
