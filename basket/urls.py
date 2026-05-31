
from django.urls import path
from . import views
#from .views import *

app_name = 'basket'


urlpatterns = [
    #path('basket/add/<int:product_id>/', add_to_basket, name='add_to_basket'),
    #path('basket/update/<int:item_id>/', update_basket, name='update_basket'),
    #path('basket/delete/<int:item_id>/', delete_from_basket, name='delete_from_basket'),
    #path('basket/summary/', basket_summary, name='basket_summary'),

	path('', views.basket_summary, name='basket_summary'),
    path('add/', views.basket_add, name='basket_add'),
    path('delete/', views.basket_delete, name='basket_delete'),
    path('update/', views.basket_update, name='basket_update'),
]
