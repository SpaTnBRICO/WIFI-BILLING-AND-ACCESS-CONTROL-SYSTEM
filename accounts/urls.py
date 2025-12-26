from django.urls import path
from . import views

urlpatterns = [
    path('signin/', views.signin, name='signin'),
    path('forgot_password/', views.forgot_password, name='forgot_password'),
    path('otp_confirmation/', views.otp_fill, name='otp'),
    path('newpassword/', views.newpassword, name='newpassword'),
]