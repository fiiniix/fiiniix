
from django.urls import path
from .views import *
from django.contrib.auth import views as auth_views


app_name = 'staffpage'


urlpatterns = [
    path('staff-area/', staff_index, name='staff_area'),
    path('staff-area/contacts/', contact_messages, name='contact_messages'),
    path('staff-area/manage/', manage_staff, name='manage_staff'),
    path('staff-area/manage/register/', register_staff, name='register_staff'),
    path('staff-area/manage/<int:user_id>/edit/', edit_staff, name='edit_staff'),
    path('staff-area/manage/<int:user_id>/delete/', delete_staff, name='delete_staff'),
    path('staff-area/users/', users_list, name='users_list'),
    path('staff-area/users/<int:user_id>/edit/', edit_user, name='edit_user'),
    path('staff-area/users/<int:user_id>/delete/', delete_user, name='delete_user'),
    path('payment/', user_payment, name='payment'),
    path('payment/<int:payment_id>/', payment_detail, name='payment_detail'),
    path('staff-area/quote-requests/', quote_requests, name='quote_requests'),
    ]
