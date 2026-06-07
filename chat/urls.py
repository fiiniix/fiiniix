
from django.urls import path
from .views import *
from django.contrib.auth import views as auth_views


app_name = 'chat'


urlpatterns = [
    path('', customer_chat, name='customer_chat'),
    path('staff/', staff_inbox, name='staff_inbox'),
    path('conversation/<int:conversation_id>/', conversation_detail, name='conversation_detail'),
    path('conversation/<int:conversation_id>/send/', send_message, name='send_message'),
]
