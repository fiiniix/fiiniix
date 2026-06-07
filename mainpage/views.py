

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
from .forms import IndustrialCoolingQuoteForm
from chat.notifications import notify_staff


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

        # Notify all staff via real-time WebSocket
        try:
            notify_staff(
                title='New Contact Message',
                message=f'{first_name} {last_name} ({email}): {subject}',
                url='/staff-area/contacts/',
                level='info',
            )
        except Exception:
            pass

        # Optionally, return a success response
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


def request_industrial_cooling_quote(request):
    if request.method == 'POST':
        form = IndustrialCoolingQuoteForm(request.POST)
        if form.is_valid():
            try:
                quote_request = form.save()
            except Exception as e:
                print(f"Error saving IndustrialCoolingQuote: {e}")
                messages.error(request, f'Cooling Quote Save Error: {e}')
                return HttpResponseRedirect(reverse('mainpage:load_inverter_cal'))

            # Notify staff about the new quote request
            try:
                notify_staff(
                    title='New Industrial Cooling Quote Request',
                    message=(
                        f'{quote_request.fullname} ({quote_request.email}) '
                        f'requested a quote for Industrial Cooling System. '
                        f'Total Power: {quote_request.total_power_watt} Watts.'
                    ),
                    url=reverse('admin:mainpage_industrialcoolingquote_change', args=[quote_request.id]),
                    level='info',
                )
            except Exception as e:
                print(f"Error sending notification: {e}")

            messages.success(request, 'Your Industrial Cooling System quote request has been sent successfully!')
            # Redirect to the same calculator page or a thank you page
            return HttpResponseRedirect(reverse('mainpage:load_inverter_cal'))
        else:
            # If the form is not valid, re-render the calculator page with errors
            error_msg = ' '.join([' '.join(x) for x in form.errors.values()])
            messages.error(request, f'Cooling Quote Error: {error_msg}')
            # You might want to pass the form back to the template to display errors
            # For now, we'll just redirect back.
            return HttpResponseRedirect(reverse('mainpage:load_inverter_cal'))
    else:
        # Handle GET request if someone tries to access this URL directly
        messages.error(request, 'Invalid request method.')
        return HttpResponseRedirect(reverse('mainpage:load_inverter_cal'))


def request_domestic_load_quote(request):
    if request.method == 'POST':
        form = DomesticLoadQuoteForm(request.POST)
        if form.is_valid():
            try:
                quote = form.save()
            except Exception as e:
                print(f"Error saving DomesticLoadQuote: {e}")
                messages.error(request, f'Domestic Quote Save Error: {e}')
                return HttpResponseRedirect(reverse('mainpage:load_inverter_cal'))
            try:
                notify_staff(
                    title='New Domestic Load Quote Request',
                    message=f'{quote.fullname} requested a {quote.inverter_rating} VA system quote.',
                    url=reverse('admin:mainpage_domesticloadquote_change', args=[quote.id]),
                    level='info',
                )
            except Exception: pass
            messages.success(request, 'Your Domestic Load quote request has been sent successfully!')
            return HttpResponseRedirect(reverse('mainpage:load_inverter_cal'))
        else:
            error_msg = ' '.join([' '.join(x) for x in form.errors.values()])
            messages.error(request, f'Domestic Quote Error: {error_msg}')
            return HttpResponseRedirect(reverse('mainpage:load_inverter_cal'))
    return HttpResponseRedirect(reverse('mainpage:load_inverter_cal'))


def request_industrial_load_quote(request):
    if request.method == 'POST':
        form = IndustrialLoadQuoteForm(request.POST)
        if form.is_valid():
            try:
                quote = form.save()
            except Exception as e:
                print(f"Error saving IndustrialLoadQuote: {e}")
                messages.error(request, f'Industrial Quote Save Error: {e}')
                return HttpResponseRedirect(reverse('mainpage:load_inverter_cal'))
            try:
                notify_staff(
                    title='New Industrial Load Quote Request',
                    message=f'{quote.fullname} requested a {quote.inverter_kva} kVA Industrial quote.',
                    url=reverse('admin:mainpage_industrialloadquote_change', args=[quote.id]),
                    level='info',
                )
            except Exception: pass
            messages.success(request, 'Your Industrial Load quote request has been sent successfully!')
            return HttpResponseRedirect(reverse('mainpage:load_inverter_cal'))
        else:
            error_msg = ' '.join([' '.join(x) for x in form.errors.values()])
            messages.error(request, f'Industrial Quote Error: {error_msg}')
            return HttpResponseRedirect(reverse('mainpage:load_inverter_cal'))
    return HttpResponseRedirect(reverse('mainpage:load_inverter_cal'))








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
