

from django.shortcuts import render, get_object_or_404
from .serializers import ServiceSerializer
from rest_framework import generics
from rest_framework import mixins
from .models import *
from authentication.models import User
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login
from .forms import *
from django.http import HttpResponse, HttpResponseRedirect
from django.core import serializers
from django.http import JsonResponse
import datetime
from django.urls import reverse
from shop.models import Category, Product
from django.contrib import messages


@login_required
def special(request):
    return HttpResponse("You are logged in !")


def home(request):
    pc = Category.objects.all()
    products = Product.objects.all().order_by('-updated')#[:3]
    context = {
        "pc": pc,
        "products": products
    }
    return render(request, 'home.html', context)

def contact_us(request):
    if request.method == 'POST':
        username_contact = request.POST.get('username', '')
        first_name = request.POST.get('firstName', '')
        last_name = request.POST.get('lastName', '')
        address = request.POST.get('address', '')
        email = request.POST.get('email', '')
        subject = request.POST.get('subject', '')
        subject_description = request.POST.get('description', '')
        phone_number = request.POST.get('phone', '')

        # Create and save the contact entry

        contacts = Contact.objects.create(
            username_contact=username_contact,
            first_name=first_name,
            last_name=last_name,
            address=address,
            email=email,
            subject=subject,
            subject_description=subject_description,
            phone_number=phone_number
        )
        # Print values to debug
        print("DEBUG: Received Data")
        print(f"Username: {username_contact}, First Name: {first_name}, Last Name: {last_name}")
        print(f"Address: {address}, Email: {email}, Subject: {subject}, Description: {subject_description}")
        print(f"Phone: {phone_number}")
        '''
        contact = Contact(
            username_contact=username_contact,
            first_name=first_name,
            last_name=last_name,
            address=address,
            email=email,
            subject=subject,
            subject_description=subject_description,
            phone_number=phone_number
        )
        '''
        # Save the instance
        contacts.save()

        # Optionally, return a success response
        #return render(request, 'mainpage/form/contact_success.html', {'contact': contacts})
        messages.success(request, 'Thank you for contacting us,'+' '+ first_name+' '+'Request has been sent')
        return render(request, 'mainpage/form/contact_us.html')

    #messages.error(request, 'Please cheack your message')

    return render(request, 'mainpage/form/contact_us.html')


def slideshows_terms(request):
    docues = SlideShowM.objects.all()
    return render(request, './mainpage/terms.html', {'docues': docues})


def all_slideshows(request):
    docu = SlideShowM.objects.all()
    return render(request, './mainpage/policies.html', {'docu': docu})


def slideshows_about(request):
    docus = SlideShowM.objects.all()
    return render(request, './mainpage/about.html', {'docus': docus})



# services section
def all_service(request):
    servs = Service.objects.all()
    return render(request, './mainpage/services/all_service.html', {'servs': servs})


def serviceCategory_list(request, sercategory_slug=None):
    sercategory = get_object_or_404(ServiceCategory, slug=sercategory_slug)
    services = Service.objects.filter(sercategory=sercategory)
    return render(request, './mainpage/services/category.html', {'sercategory': sercategory, 'services': services})


def service_detail(request, slug):
    service= get_object_or_404(Service, slug=slug)
    return render(request, './mainpage/services/detail.html', {'service': service})

def load_inverter_calu_services(request):

    return render(request, './mainpage/services/load_inverter_calcu.html')
#services section end




class ServiceGenericAPIView(generics.GenericAPIView, mixins.CreateModelMixin, mixins.ListModelMixin, mixins.RetrieveModelMixin, mixins.DestroyModelMixin, mixins.UpdateModelMixin):
    serializer_class = ServiceSerializer
    queryset = Service.objects.all()
    lookup_field = 'id'

    def get(self, request):
        return self.list(request)

    def post(self, request):
        return self.create(request)

    def put(self, request, id =None):
        return self.update(request, id)

    def delete(self, request, id):
        return self.destroy(request, id)

    def get(self, request, id=None):
        if id:
            return self.retrieve(request)
        else:
            return self.list(request)

