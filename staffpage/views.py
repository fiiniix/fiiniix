
from django.shortcuts import render, get_object_or_404, redirect
#from .serializers import ServiceSerializer
from rest_framework import generics
from rest_framework import mixins

from authentication.models import User
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login

from django.http import HttpResponse, HttpResponseRedirect
from django.core import serializers
from django.http import JsonResponse
import datetime
from django.urls import reverse
from shop.models import Category, Product
from django.contrib import messages
from payment.models import *
from authentication.models import *



@login_required(login_url="authentication:userlogin")
def staff_index(request):
    if request.user.is_staff:
        users = User.objects.all()
        payment= Payments.objects.all()
        context = {'users':users}
        return render(request, "staffpages/index.html", context)
    else:
        messages.error(request, "Only staff members are allowed on staff pages.")
        return redirect("mainpage:home")


@login_required(login_url="authentication:userlogin")
def user_payment(request):
    payment = Payments.objects.all()
    context = {'payment':payment}
    return render(request, "staffpages/pages/all_payment.html", context)

'''
@login_required(login_url="authentication:userlogin")
def user_payment(request, slug):
    items = Payments.objects.filter(user=slug)
    context = {'items':items}
    return render(request, "staffpages/pages/all_payment.html", context)
'''







