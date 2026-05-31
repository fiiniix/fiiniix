from django.urls import path, include
from .views import *
#from django.contrib.auth import views as auth_views
from rest_framework.routers import DefaultRouter


app_name = 'dtms'#smart-power-network
#router = DefaultRouter()
#router.register('station', StationViewSet, basename='station')


urlpatterns = [
    path('', index, name='home'),
    path('spsd/', StationDetails.as_view(), name='spsdata'),
    #path('sps/register/', profileRegister, name='register'),
    path('sps/station-register/', stationRegister, name='sta_register'),
    path('sps/station-register-two/', stationRegister2, name='sta_register_two'),
    path('auto/<slug:slug>', autoupload, name='auto'),
    path('search', searchStation, name='station-search'),
    path('station-location/<slug:slug>', station_location, name='location'),
    path('detail/<slug:slug>/', station_detail, name='station_detail'),
    path('station-edit/<slug:slug>/', station_edit, name='station-edit'),
    path('spspage/<slug:slug>/', station_data_detail, name='sps_page'),
    path('spsdetail/<slug:slug>/', get_spsdata, name='sps_data'),
    path('sp/<slug:slug>/', get_spsdata2, name='sp'),
    path('sp-api/<slug:slug>/', get_spsdata3, name='sp-api'),
    path('api-data-today/<slug:slug>/', get_Data_today, name='api-data-today'),
    path('power/<slug:slug>/', xter_power, name='xterpower'),
    path('get_choices/', get_choices, name='get_choices'),
    path('get_choices2/', get_choices2, name='get_choices2'),
    path('get_choices3/', get_choices3, name='get_choices3'),
    path('get_choices4/', get_choices4, name='get_choices4'),
    path('get_choices5/', get_choices5, name='get_choices5'),
    #path('get_station_list/', StationViewSet.as_view({'get': 'list'}), name='get_station_list'),
    path('get_station_list/', StationAPIView.as_view(), name='get_station_list/'),
    path('api/token/', DataAPIView.as_view(), name='data-api'),

]
