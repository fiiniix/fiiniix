

from django.shortcuts import render, get_object_or_404
#from .serializers import ServiceSerializer
from rest_framework import generics
from rest_framework import mixins
from .models import *
from django.views import View
from django.db.models.signals import post_save
from django.core.mail import send_mail
from django.conf import settings
#from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from .forms import UserForm, UserFormUpdate, OTPVerificationForm, PasswordResetForm, NewPasswordForm #LoginForm
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import redirect
from django.core import serializers
from django.http import JsonResponse
import datetime
from django.urls import reverse
from django.contrib import messages
from .signals import *
import random


@login_required
def special(request):
    return HttpResponse("You are logged in !")



class LoginView(View):
	def get(self, request):
		if request.user.is_authenticated:
			return redirect('mainpage:home')
		else:
			return render(request, 'authentications/forms/login.html')

	def post(self, request):
			email = request.POST['email']
			password = request.POST['password']

			if email and password:
				user = authenticate(email=email, password=password)
				if user:
					if user.is_active:
						login(request, user)
						request.session.set_expiry(1800)
						messages.success(request, 'Welcome,'+' ' + user.username+' '+'you are now logged in')
						staff = get_object_or_404(User, email=email)
						if staff.is_staff:
							return redirect('staffpage:staff_area')
						return redirect('mainpage:home')
					messages.error(request, 'Account is not active')
					return render(request, 'authentications/forms/login.html')
				messages.error(request, 'Invalide credentials')
				return render(request, 'authentications/forms/login.html')
			messages.error(request, 'Please fill all fields')
			return render(request, 'authentications/forms/login.html')


class LogoutView(View):
	def get(self, request):
		logout(request)
		messages.success(request, 'logout')
		return redirect('mainpage:home')


class Reg(View):
	user_form = UserForm()
	def get(self, request, data=None):
		if request.user.is_authenticated:
			return redirect('mainpage:home')
		else:
			messages.success(request, 'Please fill in your data')
			context = {'form': self.user_form}
			return render(request, 'authentications/forms/register.html', context)

	def post(self, request):
		if request.method == 'POST':
			user_form = UserForm(request.POST)
			username = request.POST.get('username', '').strip()
			first_name = request.POST.get('first_name', '').strip()
			last_name = request.POST.get('last_name', '').strip()
			email = request.POST.get('email', '').strip()
			password = request.POST.get('password', '')
			phone_number = request.POST.get('phone_number', '').strip()
			country = request.POST.get('country', '').strip()
			state = request.POST.get('state', '').strip()
			town_city = request.POST.get('town_city', '').strip()
			address_line_1 = request.POST.get('address_line_1', '').strip()
			err = {'form' :user_form}

			context = {
				'username':username, 'email':email, 'first_name':first_name, 'last_name':last_name, 'password':password,
				'phone_number':phone_number, 'country':country, 'state':state,
				'town_city':town_city, 'address_line_1':address_line_1,
				}
			if user_form.is_valid():
				if not User.objects.filter(username = username).exists():
					if not User.objects.filter(email = email).exists():
						if len(password) < 8:
							messages.error(request, 'password too short')
							return render(request, 'authentications/forms/register.html', err)

						user_data = User.objects.create_user(
							username=username, email=email, first_name=first_name, last_name=last_name,
							phone_number=phone_number or '', country=country or '',
							state=state or '', town_city=town_city or '', address_line_1=address_line_1 or '',
						)
						user = user_data
						otp = str(random.randint(100000, 999999))
						user.otp = otp
						user.set_password(password)
						user.save()

						send_mail(
                                "Your OTP Code",
                                f"Your OTP is {otp}",
                                settings.EMAIL_HOST_USER,
                                [user.email],
                                fail_silently=False,
                        )

						return redirect("authentication:verify_otp")

					messages.error(request, 'e-mail taken')
					return render(request, 'authentications/forms/register.html', err)
				messages.error(request, 'user exist')
				return render(request, 'authentications/forms/register.html', err)
			return render(request, 'authentications/forms/register.html', err)


# OTP Verification View
def verify_otp(request):
    if request.method == "POST":
        form = OTPVerificationForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data["email"]
            otp = form.cleaned_data["otp"]
            user = User.objects.filter(email=email, otp=otp).first()

            if user:
                user.email_verified = True
                user.otp = None
                user.save()
                return redirect("authentication:userlogin")
            else:
                form.add_error("otp", "Invalid OTP")
    else:
        form = OTPVerificationForm()
    return render(request, "authentications/forms/verify_otp.html", {"form": form})


# Set New Password View
def set_new_password(request):
    if request.method == "POST":
        form = NewPasswordForm(request.POST)
        if form.is_valid():
            otp = form.cleaned_data["otp"]
            new_password = form.cleaned_data["new_password"]
            user = User.objects.filter(otp=otp).first()

            if user:
                user.set_password(new_password)
                user.otp = None
                user.save()
                return redirect("authentication:userlogin")
            else:
                form.add_error("otp", "Invalid OTP")
    else:
        form = NewPasswordForm()
    return render(request, "authentications/forms/set_new_password.html", {"form": form})


# Password Reset Request View
def password_reset(request):
    if request.method == "POST":
        form = PasswordResetForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data["email"]
            user = User.objects.filter(email=email).first()

            if user:
                otp = str(random.randint(100000, 999999))
                user.otp = otp
                user.save()

                send_mail(
                    "Password Reset OTP",
                    f"Your OTP is {otp}",
                    settings.EMAIL_HOST_USER,
                    [user.email],
                    fail_silently=False,
                )

                return redirect("authentication:set_new_password")
            else:
                form.add_error("email", "User not found")
    else:
        form = PasswordResetForm()
    return render(request, "authentications/forms/password_reset.html", {"form": form})


@login_required
def profile(request):
    user = request.user
    post = User.objects.get(email=user) # This query object give logged in user profile
    context = {'post' : post}
    return render(request, 'authentications/profile-detail.html', context)


@login_required
def profile_view(request, slug):
    user = request.user
    post = User.objects.get(username=slug) # This query object give logged in user profile
    context = {'post' : post}
    return render(request, 'authentications/profile_view.html', context)



@login_required
def profile_customer(request):
    user = request.user
    pp = User.objects.get(email=user)
    if request.method == 'POST':
        user_form = UserFormUpdate(request.POST, request.FILES, instance=request.user)

        if user_form.is_valid():
            user_form.save()
            messages.success(request, 'Your profile is updated successfully')
            return redirect('authentication:edit-profile')
        else:
            messages.error(request, 'fail to save profile')
    else:
       	#try:
            user_form = UserFormUpdate(instance=request.user)
        #except:
            #profile = User.objects.create(user=request.user)
            #user_form = UserFormUpdate(instance=profile)
    return render(request, 'authentications/forms/update_profile.html', {'user_form': user_form, 'pp':pp })


@login_required
def message(request):
	if request.user.is_authenticated:
		user = request.user
		pp= get_object_or_404(User, email=user)
		if request.user.is_superuser or pp.staff_position=="HQ":
			notify = Notification.objects.all()
			context = {'messages':notify}
			return render(request, 'message/messages.html', context)
		elif pp.staff_position== "SERVICE ENGINEER" or pp.staff_position== "SMD" or pp.staff_position=="OFFICER" or pp.staff_position=="OMS":
			notify = Notification.objects.filter(area_office= pp.area_office)
			context = {'messages':notify}
			return render(request, 'message/messages.html', context)


@login_required
def message_summary(request, slug):
	notifiy_detail = Notification.objects.filter(user=slug)
	context = {'messages':notifiy_detail }
	return render(request, 'message/messages_detail.html', context)
