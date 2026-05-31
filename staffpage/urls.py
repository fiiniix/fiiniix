
from django.urls import path
from .views import *
from django.contrib.auth import views as auth_views


app_name = 'staffpage'


urlpatterns = [
    path('staff-area/', staff_index, name='staff_area'),
    path('payment/', user_payment, name='payment'),

    ]
