from urllib import request
from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
#from authentications.decorators import login_required
from rest_framework import generics
from rest_framework import mixins
from .models import *
from .forms import *
from authentications.models import Notification
from django.http import JsonResponse
import datetime
from authentications.models import Notification

from django.core import serializers
import numpy as np
from django.views.generic.list import ListView
from django.views import View
from django.utils import timezone
from authentications.models import User
from django.contrib.auth.mixins import LoginRequiredMixin

import json
from django.http import JsonResponse
from django.contrib import messages
import folium
import geocoder
from django.http import HttpResponse

from rest_framework import viewsets
from .serializers import *
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.authentication import BasicAuthentication, TokenAuthentication
from rest_framework.views import APIView
from rest_framework.decorators import authentication_classes, permission_classes, api_view
from rest_framework.permissions import IsAuthenticated


from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync



@login_required
def index(request):
    channel_layer = get_channel_layer()
    if request.user.is_authenticated:
        user = request.user
        user_id = request.user.id
        searchForm = SearchStation()
        profile = User.objects.get(email=user)
        pp= get_object_or_404(User, email=user)
        #try: 
        if request.user.is_superuser:  
            station = Station.objects.all()
            context={'station':station, 'searchForm':searchForm}
            notififications = Notification.objects.all()
            for notif in notififications:
                async_to_sync(channel_layer.group_send)(
                    f"user_{user_id}", 
                    {
                        "type": "send_notification", 
                        "message": notif.message, 
                        "station_code": notif.station_codes, 
                        "timestamp": str(notif.timestamp)  # Cast timestamp to string
                    }
                )
            return render(request, 'iotPowerSystem/frontpage.html',context)
        
        elif pp.staff_position=="HQ":
            station = Station.objects.filter(company = profile.company)
            for s in station:
                notififications = Notification.objects.filter(station_codes = s.code)
                for notif in notififications:
                    print(notif.message)
                    async_to_sync(channel_layer.group_send)(
                        f"user_{user_id}", 
                        {
                            "type": "send_notification", 
                            "message": notif.message, 
                            "station_code": notif.station_codes, 
                            "timestamp": str(notif.timestamp)  # Cast timestamp to string
                        }
                    )
            return render(request, 'iotPowerSystem/frontpage.html',{'station':station, 'searchForm':searchForm})
        
        elif pp.staff_position=="REGIONAL" or pp.staff_position=="MTECH":         
            station = Station.objects.filter(regional_office = profile.regional_office)
            for s in station:
                notififications = Notification.objects.filter(station_codes = s.code)
                for notif in notififications:
                    print(notif.message)
                    async_to_sync(channel_layer.group_send)(
                        f"user_{user_id}", 
                        {
                            "type": "send_notification", 
                            "message": notif.message, 
                            "station_code": notif.station_codes, 
                            "timestamp": str(notif.timestamp)  # Cast timestamp to string
                        }
                    )
            return render(request, 'iotPowerSystem/frontpage.html',{'station':station, 'searchForm':searchForm})
        
        elif pp.staff_position=="SMD" or pp.staff_position=="OMS" or pp.staff_position=="DSO":            
            station = Station.objects.filter(area_office = profile.area_office)
            for s in station:
                notififications = Notification.objects.filter(station_codes = s.code)
                for notif in notififications:
                    print(notif.message)
                    async_to_sync(channel_layer.group_send)(
                        f"user_{user_id}", 
                        {
                            "type": "send_notification", 
                            "message": notif.message, 
                            "station_code": notif.station_codes, 
                            "timestamp": str(notif.timestamp)  # Cast timestamp to string
                        }
                    )
            return render(request, 'iotPowerSystem/frontpage.html',{'station':station , 'searchForm':searchForm})
        
        elif pp.staff_position== "SERVICE ENGINEER" or pp.staff_position=="OFFICER":
            #station = Station.objects.filter( service_centre = profile.service_centre , profile = profile ) #this is for AND statement
            #station = Station.objects.filter( service_centre = profile.service_centre) | Station.objects.filter(profile = profile) #this is for OR statement
            station = Station.objects.filter( service_centre = profile.service_centre)
            for s in station:
                notififications = Notification.objects.filter(station_codes = s.code)
                for notif in notififications:
                    print(notif.message)
                    async_to_sync(channel_layer.group_send)(
                        f"user_{user_id}", 
                        {
                            "type": "send_notification", 
                            "message": notif.message, 
                            "station_code": notif.station_codes, 
                            "timestamp": str(notif.timestamp)  # Cast timestamp to string
                        }
                    )
            return render(request, 'iotPowerSystem/frontpage.html',{'station':station , 'searchForm':searchForm})
        
        #elif pp.staff_position== "SERVICE ENGINEER" or pp.staff_position=="OFFICER":
        #    station = Station.objects.filter(profile = profile)
        #    return render(request, 'iotPowerSystem/frontpage.html',{'station':station , 'searchForm':searchForm})
        else:
            messages.warning(request, 'User not registar')
            for notif in notififications:
                async_to_sync(channel_layer.group_send)(
                    f"user_{user_id}", 
                        {"type": "send_notification", "message": "No notifications", "station_code": "N/A", "timestamp": "N/A"}
                )  
            return render(request, 'iotPowerSystem/frontpage.html')

    else:
        return redirect('authentications:userlogin')                          


@login_required
def searchStation(request):
    user = request.user
    profile = User.objects.get(email=user)
    pp= get_object_or_404(User, email=user)
    searchForm = SearchStation()
    ''' 
    if request.method == 'GET':
        if searchForm.is_valid():
            code = searchForm.cleaned_data.get('code', '')
            print(code)
            results = Station.objects.filter(code__icontains=code)
            print(results)
            return render(request, 'iotPowerSystem/pages/station_search_result.html', {'results':results, 'searchForm':searchForm})
            
        elif searchForm.is_valid() and pp.staff_position=="HQ":
            search_query = searchForm.cleaned_data.get('code')
            results = Station.objects.filter(company=profile.company, code=search_query)
            return render(request, 'iotPowerSystem/frontpage.html', {'results':results, 'searchForm':searchForm})
        elif searchForm.is_valid() and pp.staff_position=="SERVICE ENGINEER"or pp.staff_position=="OFFICER":
            search_query = searchForm.cleaned_data.get('code')
            results = Station.objects.filter(profile = profile, code=search_query)
            return render(request, 'iotPowerSystem/pages/station_search_result.html', {'results':results , 'searchForm':searchForm})
    '''
    query = request.GET.get('q')
    if query:
        results =   Station.objects.filter(code__icontains=query) | Station.objects.filter(area_office__icontains=query) | Station.objects.filter(regional_office__icontains=query) | Station.objects.filter(station_name__icontains=query)| Station.objects.filter(state__icontains=query) #| Station.objects.filter(local_gov_area__icontains=query)  
    else:
        results = Station.objects.none() 
    return render(request, 'iotPowerSystem/pages/station_search_result.html', {'query':query, 'results':results,'searchForm':searchForm})
   

@login_required
def station_location(request, slug):
    #station = Station.objects.filter()
    station = get_object_or_404(Station, code=slug)
    #address = Search.objects.all().last()
    #location = geocoder.osm(address)
    lat = station.latitude 
    lng = station.longtitudes
    #country = location.country
    #if lat == None or lng == None:
        #address.delete()
    #    return HttpResponse('You address input is invalid or not register')

    # Create Map Object
    m = folium.Map(location=[19, -12], zoom_start=2)

    folium.Marker([lat, lng], tooltip='Click for more',
                  popup=station.location).add_to(m)
    # Get HTML Representation of Map Object
    m = m._repr_html_()
    context = {
        'm': m,
        
    }
    return render(request, 'iotPowerSystem/pages/station_location.html', context)


@login_required
def stationRegister2(request):
    station_form2 = StationForm2()
    company_choices = Company.objects.values_list('id','name')
    state_choices = State.objects.values_list('id','stateName')   
    station_form2.fields['company'].choices = company_choices
    station_form2.fields['state'].choices= state_choices
    if request.method == 'POST':
        station_form2 = StationForm2(request.POST)
        if station_form2.is_valid():
            station_form2.save()
            messages.success(request, 'Your profile is updated successfully')
            return redirect('smartpower:home')  
    return render(request, 'iotPowerSystem/pages/stationRegister2.html', {'station_form':station_form2})


def get_choices(request):
    state_id = request.GET.get('state_id')
    lga = LGA.objects.values_list('id', 'localGovName').filter(state_id=state_id)
    print(lga)
    return JsonResponse(list(lga), safe=False)


@login_required
def stationRegister(request):
    station_form = StationForm()

    person = Station.objects.all()
    for st in person:
        for sc in st.profile.all():
            ty = sc
            print(ty)
    '''
    
    person = Station.objects.all()
    print(person)
    for t in person:
        prs = User.objects.filter(email = )
        print(prs)
   
        for p in prs:
            e = p.station_user.all()
            print(e)
    '''            
    company_choices = Company.objects.values_list('name', 'slug')
    state_choices = State.objects.values_list('stateName', 'slug') 
    station_form.fields['company'].choices = company_choices
    station_form.fields['state'].choices= state_choices
    if request.method == 'POST':
        station_form = StationForm(request.POST)
        if station_form.is_valid():
            station_form.save()
            messages.success(request, 'Your profile is updated successfully')
            return redirect('smartpower:home')
    return render(request, 'iotPowerSystem/pages/stationRegister.html', {'station_form':station_form})


def get_choices2(request):
    state_id = request.GET.get('state_id')
    choices_id = State.objects.get(stateName=state_id)
    lga_choices = LGA.objects.values_list('localGovName','slug').filter(state_id=choices_id.id)
    return JsonResponse(list(lga_choices), safe=False)


def get_choices3(request):
    company_id = request.GET.get('company_id')
    choices_id = Company.objects.get(name=company_id)
    region_choices = Region.objects.values_list('name', 'slug').filter(company_id=choices_id.id)
    return JsonResponse(list(region_choices), safe=False)


def get_choices4(request):
    regional_office_id = request.GET.get('regional_office_id')
    print(regional_office_id)
    choices_id = Region.objects.get(name=regional_office_id)
    area_office_choices = AreaOffice.objects.values_list('name','slug').filter(region_id=choices_id.id)
    return JsonResponse(list(area_office_choices), safe=False)


def get_choices5(request):
    area_office_id = request.GET.get('area_office_id')
    choices_id = AreaOffice.objects.get(name=area_office_id)
    service_entre_choices = ServiceCentre.objects.values_list('name','slug').filter(areaOffice_id=choices_id.id)
    return JsonResponse(list(service_entre_choices), safe=False)


@login_required
def station_detail(request, slug):
    station = get_object_or_404(Station, code=slug)
    #return render(request, 'iotPowerSystem/pages/station_details.html', {'station': station})
    return render(request, 'iotPowerSystem/pages/stationDetail.html', {'station': station})


@login_required
def station_edit(request, slug):
    inst = Station.objects.get(code=slug)
    stationUpdateForm =StationUpdate(instance=inst)
    company_choices = Company.objects.values_list('name', 'slug')
    state_choices = State.objects.values_list('stateName', 'slug')
    stationUpdateForm.fields['company'].choices = company_choices
    stationUpdateForm.fields['state'].choices= state_choices
    if request.method == 'POST':
        stationUpdateForm = StationUpdate(request.POST, instance=inst)
        if stationUpdateForm.is_valid():
            stationUpdateForm.save()
            messages.success(request, 'Your profile is updated successfully')
            return redirect('iotPowerSystem:station-edit', slug)
        else:
            messages.error(request, 'fail to save profile')
    else:
       	#try:
            stationUpdateForm =StationUpdate(instance=inst)
        #except:
            #profile = User.objects.create(user=request.user)
            #stationUpdateForm = UserFormUpdate(instance=profile)
    return render(request, 'iotPowerSystem/pages/station_edit.html', {'stationUpdateForm': stationUpdateForm, 'pp':inst })


@login_required
def station_data_detail(request, slug):
    #data = get_object_or_404(Data, station_code=slug)
    data = Data.objects.filter(station_code = slug)
    station = slug
    return render(request, 'iotPowerSystem/pages/station_data.html', {'data': data, 'st':station})


@login_required
def autoupload(request, slug):
    try:
        num = Data.objects.filter(station_code = slug).last()
        numSerial = serializers.serialize('json', [ num ])
        return JsonResponse({'numSerial' : numSerial}, status=200)
    except:
        messages.warning(request, 'no data recieve from the station')
        return redirect('smartpower:home')
    

@login_required
def xter_power(request, slug):
    st = Station.objects.get(code = slug)
    num = Data.objects.filter(station_code = slug).last()
    s_cod = num.station_code
    temp = num.temp
    sum_power = num.power_b+num.power_r+num.power_y
    max_power = (sum_power*1.732*0.8)/3
    power_percent = (max_power/st.max_power)*100
    if power_percent <= 70:
        notifications = "transformer is loaded over 70 %\ of it capacity"
        notify = Notification.objects.create(message=notifications, station=slug)
        notify.save()
    if temp <=50:
         temp_notify = "Transformer temperature is on 50 degree centig"
         temp_notiifies = Notification.objects.create(message=temp_notify, station = slug)
         temp_notiifies.save()     
    
    power_percent = str(power_percent)
    max_p = power_percent + "%"
    numSerial = json.dumps(max_p)   #json.dumps() function will convert a subset of Python objects into a json string. Not all objects are convertible and you may need to create a dictionary of data you wish to expose before serializing to JSON.
    #data = json.loads(request.body) #from fastAPI body: JSON.stringify(data) #json.load() : it accepts a file object. To read JSON data from a file and convert it into a dictionary
    #numSerial = serializers.serialize('json', max_power)
    s_code = json.dumps(s_cod)
    return JsonResponse({'numSerial' : numSerial, 's_code':s_code}, status=200)


class StationDetails(View):
    def get_model(self):
        models = get_object_or_404(Station, code=self.slug)
        try:
            today1 = datetime.date.today()
            labels = []
            volt_r = []
            volt_y = []
            volt_b = []
            amp_r = []
            amp_y = []
            amp_b = []
            av_r = []
            av_y = []
            av_b = []
            temp = []
            time = []
            objs = Data.objects.all().values('voltage_r', 'voltage_y', 'voltage_b','currents_r', 'currents_y', 'currents_b','power_r', 'power_y', 'power_b', 'temp', 'hourly').filter(days=today1, station_code=models.code).order_by('-id','station_code')[:10]
            for entry in objs:
                labels.append(entry['hourly'])
                volt_r.append(entry['voltage_r'])
                volt_y.append(entry['voltage_y'])
                volt_b.append(entry['voltage_b'])
                amp_r.append(entry['currents_r'])
                amp_y.append(entry['currents_y'])
                amp_b.append(entry['currents_b'])
                av_r.append(entry['power_r'])
                av_y.append(entry['power_y'])
                av_b.append(entry['power_b'])
                temp.append(entry['temp'])
                time.append(entry['hourly'])
            return JsonResponse(data={
                'labels': labels,
                'volt_r' : volt_r, 'volt_y' : volt_y, 'volt_b' : volt_b,
                'amp_r' : amp_r, 'amp_y' : amp_y, 'amp_b' : amp_b,
                'av_r' : av_r, 'av_y' : av_y, 'av_b' : av_b,'temp':temp, 'time':time,
            })
        except:
            return JsonResponse(data = {'labels': labels,
                'volt_r':0, 'volt_y':0, 'volt_b':0,
                'amp_r':0, 'amp_y':0, 'amp_b':0,
                'av_r':0, 'av_y':0, 'av_b':0 ,'temp':0, 'time':today1,
                                    
                                    }, status=200)


@login_required
def get_spsdata(request, slug):
    
        try:
            today1 = datetime.date.today()
            labels = []
            volt_r = []
            volt_y = []
            volt_b = []
            amp_r = []
            amp_y = []
            amp_b = []
            av_r = []
            av_y = []
            av_b = []
            temp = []
            time = []
            objs = Data.objects.all().values('voltage_r', 'voltage_y', 'voltage_b','currents_r', 'currents_y', 'currents_b','power_r', 'power_y', 'power_b', 'temp', 'hourly').filter(days=today1, station_code=slug).order_by('-id','station_code')[:10]
            for entry in objs:
                labels.append(entry['hourly'])
                volt_r.append(entry['voltage_r'])
                volt_y.append(entry['voltage_y'])
                volt_b.append(entry['voltage_b'])
                amp_r.append(entry['currents_r'])
                amp_y.append(entry['currents_y'])
                amp_b.append(entry['currents_b'])
                av_r.append(entry['power_r'])
                av_y.append(entry['power_y'])
                av_b.append(entry['power_b'])
                temp.append(entry['temp'])
                time.append(entry['hourly'])
            return JsonResponse(data={
                'labels': labels,
                'volt_r' : volt_r, 'volt_y' : volt_y, 'volt_b' : volt_b,
                'amp_r' : amp_r, 'amp_y' : amp_y, 'amp_b' : amp_b,
                'av_r' : av_r, 'av_y' : av_y, 'av_b' : av_b,'temp':temp, 'time':time,
            })
        except:
            return JsonResponse(data = {'labels': labels,
                'volt_r':0, 'volt_y':0, 'volt_b':0,
                'amp_r':0, 'amp_y':0, 'amp_b':0,
                'av_r':0, 'av_y':0, 'av_b':0 ,'temp':0, 'time':today1,
                                    
                                    }, status=200)


@login_required
def get_spsdata2(request, slug):
        print(slug)
        try:
            today1 = datetime.date.today()
            labels = []
            volt_r = []
            volt_y = []
            volt_b = []
            amp_r = []
            amp_y = []
            amp_b = []
            av_r = []
            av_y = []
            av_b = []
            temp = []
            time = []
            code = []
            dy = []
            objs = Data.objects.all().values('voltage_r', 'voltage_y', 'voltage_b','currents_r', 'currents_y', 'currents_b','power_r', 'power_y', 'power_b', 'temp', 'hourly','station_code','days').filter(days=today1, station_code=slug).order_by('-id','station_code')[:1]
            for entry in objs:
                labels.append(entry['hourly'])
                volt_r.append(entry['voltage_r'])
                volt_y.append(entry['voltage_y'])
                volt_b.append(entry['voltage_b'])
                amp_r.append(entry['currents_r'])
                amp_y.append(entry['currents_y'])
                amp_b.append(entry['currents_b'])
                av_r.append(entry['power_r'])
                av_y.append(entry['power_y'])
                av_b.append(entry['power_b'])
                temp.append(entry['temp'])
                time.append(entry['hourly'])
                code.append(entry['station_code'])
                dy.append(entry['days'])
            return JsonResponse(data={
                'labels': labels,
                'volt_r' : volt_r, 'volt_y' : volt_y, 'volt_b' : volt_b,
                'amp_r' : amp_r, 'amp_y' : amp_y, 'amp_b' : amp_b,
                'av_r' : av_r, 'av_y' : av_y, 'av_b' : av_b,'temp':temp, 'time':time, 'code':slug, 'dy':today1,
            })
        except:
            return JsonResponse(data = {'labels': labels,
                'volt_r':0, 'volt_y':0, 'volt_b':0, 'amp_r':0, 'amp_y':0, 'amp_b':0,
                'av_r':0, 'av_y':0, 'av_b':0 ,'temp':0, 'time':time,'code':slug, 'dy':today1,}, status=200)


@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def get_spsdata3(request, slug):
        print(slug)
        try:
            today1 = datetime.date.today()
            labels = []
            volt_r = []
            volt_y = []
            volt_b = []
            amp_r = []
            amp_y = []
            amp_b = []
            av_r = []
            av_y = []
            av_b = []
            temp = []
            time = []
            code = []
            dy = []
            objs = Data.objects.all().values('voltage_r', 'voltage_y', 'voltage_b','currents_r', 'currents_y', 'currents_b','power_r', 'power_y', 'power_b', 'temp', 'hourly','station_code','days').filter(days=today1, station_code=slug).order_by('-id','station_code')[:1]
            for entry in objs:
                labels.append(entry['hourly'])
                volt_r.append(entry['voltage_r'])
                volt_y.append(entry['voltage_y'])
                volt_b.append(entry['voltage_b'])
                amp_r.append(entry['currents_r'])
                amp_y.append(entry['currents_y'])
                amp_b.append(entry['currents_b'])
                av_r.append(entry['power_r'])
                av_y.append(entry['power_y'])
                av_b.append(entry['power_b'])
                temp.append(entry['temp'])
                time.append(entry['hourly'])
                code.append(entry['station_code'])
                dy.append(entry['days'])
            return JsonResponse(data={
                'labels': labels,
                'volt_r' : volt_r, 'volt_y' : volt_y, 'volt_b' : volt_b,
                'amp_r' : amp_r, 'amp_y' : amp_y, 'amp_b' : amp_b,
                'av_r' : av_r, 'av_y' : av_y, 'av_b' : av_b,'temp':temp, 'time':time, 'code':slug, 'dy':today1,
            })
        except:
            return JsonResponse(data = {'labels': labels,
                'volt_r':0, 'volt_y':0, 'volt_b':0, 'amp_r':0, 'amp_y':0, 'amp_b':0,
                'av_r':0, 'av_y':0, 'av_b':0 ,'temp':0, 'time':time,'code':slug, 'dy':today1,}, status=200)


@api_view(['GET'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def get_Data_today(request, slug):
    today1 = datetime.date.today()
    #objs = Data.objects.filter(days=today1, station_code=slug)[:5]
    objs = Data.objects.filter(days=today1, station_code=slug)
    data = DataSerializer(objs, many=True)
    print(data.data)
    return Response(data.data)


'''



@api_view(['GET'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def get_Data_today(request, slug):
    today1 = datetime.date.today()
    readings = Data.objects.filter(days=today1, station_code=slug).order_by('hourly')[:5]
    #data = DataSerializer(objs, many=True)
    data =  {
        'timestamps': [reading.hourly for reading in readings],
        'phase_a': [reading.power_r for reading in readings],
        'phase_b': [reading.power_y for reading in readings],
        'phase_c': [reading.power_b for reading in readings],
    }
    print(readings)
    return Response(data)
    
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def get_Data_today(request, slug):
        print(slug)
        try:
            today1 = datetime.date.today()
            labels = []
            volt_r = []
            volt_y = []
            volt_b = []
            amp_r = []
            amp_y = []
            amp_b = []
            av_r = []
            av_y = []
            av_b = []
            temp = []
            time = []
            code = []
            dy = []
            objs = Data.objects.all().values('voltage_r', 'voltage_y', 'voltage_b','currents_r', 'currents_y', 'currents_b','power_r', 'power_y', 'power_b', 'temp', 'hourly','station_code','days').filter(days=today1, station_code=slug).order_by('-id','station_code')[:10]
            for entry in objs:
                labels.append(entry['hourly'])
                volt_r.append(entry['voltage_r'])
                volt_y.append(entry['voltage_y'])
                volt_b.append(entry['voltage_b'])
                amp_r.append(entry['currents_r'])
                amp_y.append(entry['currents_y'])
                amp_b.append(entry['currents_b'])
                av_r.append(entry['power_r'])
                av_y.append(entry['power_y'])
                av_b.append(entry['power_b'])
                temp.append(entry['temp'])
                time.append(entry['hourly'])
                code.append(entry['station_code'])
                dy.append(entry['days'])
            return JsonResponse(data={
                'labels': labels,
                'volt_r' : volt_r, 'volt_y' : volt_y, 'volt_b' : volt_b,
                'amp_r' : amp_r, 'amp_y' : amp_y, 'amp_b' : amp_b,
                'av_r' : av_r, 'av_y' : av_y, 'av_b' : av_b,'temp':temp, 'time':time, 'code':slug, 'dy':today1,
            })
        except:
            return JsonResponse(data = {'labels': labels,
                'volt_r':0, 'volt_y':0, 'volt_b':0, 'amp_r':0, 'amp_y':0, 'amp_b':0,
                'av_r':0, 'av_y':0, 'av_b':0 ,'temp':0, 'time':time,'code':slug, 'dy':today1,}, status=200)
'''


'''def autodata(request, slug):
    from .consumers import send_data_to_clients
    try:
        num = Data.objects.filter(station_code = slug).last()
        data = serializers.serialize('json', [ num ])
        send_data_to_clients(slug ,data)
    except:
        messages.warning(request, 'no data recieve from the station')
        return redirect('smartpower:home')'''


class StationAPIView(APIView):
    #authentication_classes = [BasicAuthentication]
    #permission_classes = [permissions.IsAuthenticated]
    #permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    def post(self, request):
        slug = request.data.get('slug')
        try:
            profile = User.objects.get(email=slug)
            print(profile)
            pp= get_object_or_404(User, email=slug)
            if request.user.is_superuser:  
                queryset = Station.objects.all()
                serializer = StationSerializer(queryset, many=True)
                return Response(serializer.data)
            elif pp.staff_position=="HQ":
                queryset = Station.objects.filter(company = profile.company)
                serializer = StationSerializer(queryset, many=True)
                return Response(serializer.data)
            elif pp.staff_position=="REGIONAL" or pp.staff_position=="MTECH":         
                queryset = Station.objects.filter(regional_office = profile.regional_office)
                serializer = StationSerializer(queryset, many=True)
                return Response(serializer.data)
            elif pp.staff_position=="SMD" or pp.staff_position=="OMS" or pp.staff_position=="DSO":            
                queryset = Station.objects.filter(area_office = profile.area_office)
                serializer = StationSerializer(queryset, many=True)
                return Response(serializer.data)
            elif pp.staff_position== "SERVICE ENGINEER" or pp.staff_position=="OFFICER":
                #queryset = Station.objects.filter( service_centre = profile.service_centre) | Station.objects.filter(profile = profile)
                queryset = Station.objects.filter( service_centre = profile.service_centre)
                serializer = StationSerializer(queryset, many=True)
                return Response(serializer.data)
            else:
                masg=messages.warning(request, 'User not registar')  
                return JsonResponse(masg) 
        except:
            pass    
  

class DataAPIView(APIView):
    def post(self, request):
        #profile = User.objects.filter(user=request.user)
        slug = request.data.get('slug')
        today1 = datetime.date.today()
        last_data = Data.objects.filter(station_code=slug).last()
        if last_data:
            return Response({
                'hourly' : last_data.hourly,
                'voltage_r' : last_data.voltage_r,
                'voltage_y' : last_data.voltage_y,
                'voltage_b' : last_data.voltage_b,
                'currents_r' : last_data.currents_r,
                'currents_y' : last_data.currents_y,
                'currents_b' : last_data.currents_b,
                'power_r' : last_data.power_r,
                'power_y' : last_data.power_y,
                'power_b' : last_data.power_b,
                'temp' : last_data.temp,
                'station_code ': last_data.station_code
            })
        return Response({'error': 'No data found'}, status=404)































# views.py or models.py
'''
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

def send_notification(user, notification):
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        f'user_{user.id}',
        {
            'type': 'send_notification',
            'notification': notification
        }
    )

@login_required
def profile(request):
    if request.method == 'POST':
        profile_form = UserSPSForm(request.POST, request.FILES, instance=request.user.userprofile)

        if profile_form.is_valid():
        #if user_form.is_valid() :
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile is updated successfully')
            return redirect('smartpower:home')
    else:
       	try:
            user_form = UserFormUpdate(instance=request.user)
            profile_form = UserProfileInfoForm(instance=request.user.userprofile)
        except:
            profile = UserProfileInfo.objects.create(user=request.user)
            user_form = UserFormUpdate(instance=request.user)
            profile_form = UserProfileInfoForm(instance=profile)
        

    return render(request, 'apps/authentication/forms/update_profile.html', {'user_form': user_form, 'profile_form':profile_form })




    
@login_required
def stationRegister(request):
    station_form = StationForm()
    company_choices = Company.objects.values_list('id','name')
    state_choices = State.objects.values_list('id','stateName')
    
    station_form.fields['company'].choices = company_choices
    station_form.fields['state'].choices= state_choices
    if request.method == 'POST':
        station_form = StationForm(request.POST)
        if station_form.is_valid():
            station_form.save()
            messages.success(request, 'Your profile is updated successfully')
            return redirect('smartpower:home')
    return render(request, 'iotPowerSystem/pages/stationRegister.html', {'station_form':station_form})

def get_choices2(request):
    state_id = request.GET.get('state_id')
    lga_choices = LGA.objects.values_list('id','localGovName').filter(state_id=state_id)
    return JsonResponse(list(lga_choices), safe=False)

def get_choices3(request):
    company_id = request.GET.get('company_id')
    #region_choices = Region.objects.values_list('id','name').filter(company_id=company_id)
    region_choices = Region.objects.values_list('id','name').filter(company_id=company_id)
    return JsonResponse(list(region_choices), safe=False)
    #serialized_data  = serializers.serialize('json', [region_choices ])
    #return JsonResponse({'serialized_data':serialized_data}, safe=False)

def get_choices4(request):
    regional_office_id = request.GET.get('regional_office_id')
    print(regional_office_id)
    area_office_choices = AreaOffice.objects.values_list('id','name').filter(region_id=regional_office_id)
    return JsonResponse(list(area_office_choices), safe=False)

'''
#https://stackoverflow.com/questions/70421105/cannot-resolve-keyword-user-into-field-choices-are-create-account-email-fu
#https://www.google.com/search?client=firefox-b-d&q=%27Cannot+resolve+keyword+%27user%27+into+field.%27+error+after+creating+custom+User+model+class++and+call+%27+request.user+in+views.py+in+django+project
#f_requests = UserProfile.objects.filter(id=user.id)
#profile = UserProfile.objects.get(user=user)
#profile = UserProfile.objects.all().values('company','regional_office','area_office','staff_level','staff_position').filter(user=user)        
