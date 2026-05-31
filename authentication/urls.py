
from django.urls import path
from .views import *
from django.contrib.auth import views as auth_views


app_name = 'authentication'


urlpatterns = [
    path('edit-profile/', profile_customer, name='edit-profile'),
    path('user_login', LoginView.as_view(), name='userlogin'),
    path('profile/', profile, name='profile'),
    path('profile-view/<slug:slug>/', profile_view, name='profileview'),
    path('register/', Reg.as_view(), name='register'),
    path('logout', LogoutView.as_view(), name='logout'),
    path('notification', message, name='notification'),
    path('verify-otp', verify_otp, name='verify_otp'),
    path('set-new-password', set_new_password, name='set_new_password'),
    path('password-reset', password_reset, name='password_reset'),
    path('notify-detail/<slug:slug>', message_summary, name='notify-detail'),

]
