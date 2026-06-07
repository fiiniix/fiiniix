from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views import View
from django.conf import settings
from django.urls import reverse
from .models import Payments
from decimal import Decimal
import requests
import uuid
from basket.models import *
from basket.views import item_to_pay, delete_after_paying
from chat.notifications import notify_staff, notify_user

@login_required
def flw_payment_data(request):
    return render(request, "payment/flw_initiate_payment.html")


@login_required
def paystack_payment_data(request):
    return render(request, "payment/paystack_initiate_payment.html")


@login_required
def paystack_initialize_payment(request):
    user = request.user
    email = user.email
    first_name = user.first_name
    total_amount = request.POST.get('total_amount')
    payment_company_use = request.POST.get('payment_company')
    total_amount = int(Decimal(total_amount) * 100)  # Convert to kobo
    # Get all basket items and convert to JSON string
    basket_items_json = item_to_pay(user.id)

    headers = {
        'Authorization': f'Bearer {settings.PAYSTACK_SECRET_KEY}',
        'Content-Type': 'application/json',
        }
    data = {
        'email': email,
        'amount': total_amount,
        'callback_url': request.build_absolute_uri(reverse('payment:paystack_verify_payment')),
    }
    response = requests.post(f'{settings.PAYSTACK_BASE_URL}/transaction/initialize', headers=headers, json=data)
    response_data = response.json()
    if response_data['status']:
        # Create payment record with stored basket items
        payment = Payments.objects.create(
            user=user,
            email=email,
            total_amount=total_amount,
            payment_company_use = payment_company_use,
            first_name=first_name,
            refs_pay=response_data['data']['reference'],
            reference=str(uuid.uuid4()),
            status='initialized',
            basket_item=basket_items_json
        )
        notify_staff(
            "New payment initialized",
            f"{email} started a Paystack payment.",
            reverse('staffpage:payment_detail', args=[payment.id]),
            "info",
        )
        return redirect(response_data['data']['authorization_url'])
    else:
        # Handle error
        pass

@login_required
def paystack_verify_payment(request):
    user = request.user
    reference = request.GET.get('reference')
    payment = Payments.objects.get(refs_pay=reference)
    headers = {
        'Authorization': f'Bearer {settings.PAYSTACK_SECRET_KEY}',
    }
    response = requests.get(f'{settings.PAYSTACK_BASE_URL}/transaction/verify/{reference}', headers=headers)
    response_data = response.json()
    if response_data['status'] and response_data['data']['status'] == 'success':
        payment.status = 'success'
        delete_after_paying(user.id)
        payment.save()
        notify_staff(
            "Payment successful",
            f"{payment.email} completed payment for {payment.total_amount}.",
            reverse('staffpage:payment_detail', args=[payment.id]),
            "success",
        )
        notify_user(
            payment.user_id,
            "Payment received",
            "Your payment was successful. Our staff will process your order.",
            "",
            "success",
        )
        # Clear the user's basket or perform other post-payment actions
        return render(request, 'payment/paystack_success.html')
    else:
        payment.status = 'failed'
        payment.save()
        notify_user(
            payment.user_id,
            "Payment failed",
            "Your payment could not be verified. Please try again.",
            "",
            "warning",
        )
        return render(request, 'payment/paystack_failed.html')



class FlwInitiatePaymentView(View):
    def post(self, request, *args, **kwargs):
        user = request.user
        email = user.email
        first_name = user.first_name
        total_amount = request.POST.get('total_amount')
        payment_company_use = request.POST.get('payment_company', 'Flutterwave')
        reference = str(uuid.uuid4())

        # Get all basket items and convert to JSON string
        basket_items_json = item_to_pay(user.id)

        # Create payment record with stored basket items
        payment = Payments.objects.create(
            user=user,
            email=email,
            first_name=first_name,
            total_amount=total_amount,
            reference=reference,
            basket_item=basket_items_json,  # Store items
            payment_company_use = payment_company_use
        )
        notify_staff(
            "New payment initialized",
            f"{email} started a Flutterwave payment.",
            reverse('staffpage:payment_detail', args=[payment.id]),
            "info",
        )


        headers = {
            'Authorization': f'Bearer {settings.FLW_SECRET_KEY}',
            'Content-Type': 'application/json'
        }
        data = {
            "tx_ref": reference,
            "amount": total_amount,
            "currency": "NGN",
            "redirect_url": request.build_absolute_uri(reverse('payments:flw_payment_callback')),
            "customer": {
                "email": email,
                "name": first_name
            },
            "customizations": {
                "title": "Basket Purchase",
                "description": "Payment for items in cart"
            }
        }
        response = requests.post('https://api.flutterwave.com/v3/payments', json=data, headers=headers)
        response_data = response.json()

        if response_data['status'] == 'success':
            payment_link = response_data['data']['link']
            delete_after_paying(user.id)
            return redirect("shop:product")
        else:
            return render(request, 'payment/payment_failed.html', {'response': response_data})




class PaymentCallbackView(View):
    def get(self, request, *args, **kwargs):
        status = request.GET.get('status')
        tx_ref = request.GET.get('tx_ref')
        payment = get_object_or_404(Payments, reference=tx_ref)

        if status == 'successful':
            payment.status = 'successful'
            payment.save()
            notify_staff(
                "Payment successful",
                f"{payment.email} completed payment for {payment.total_amount}.",
                reverse('staffpage:payment_detail', args=[payment.id]),
                "success",
            )
            notify_user(
                payment.user_id,
                "Payment received",
                "Your payment was successful. Our staff will process your order.",
                "",
                "success",
            )
            # Process the order: e.g., clear the basket, send confirmation email
            return render(request, 'payment_success.html', {'payment': payment})
        else:
            payment.status = 'failed'
            payment.save()
            notify_user(
                payment.user_id,
                "Payment failed",
                "Your payment could not be verified. Please try again.",
                "",
                "warning",
            )
            return render(request, 'payment_failed.html', {'payment': payment})
























'''
class InitiatePaymentView(View):
    def post(self, request, *args, **kwargs):
        user = request.user
        email = user.email
        first_name = user.first_name
        total_amount = request.POST.get('total_amount')
        reference = str(uuid.uuid4())

        payment = Payment.objects.create(
            user=user,
            email=email,
            first_name=first_name,
            total_amount=total_amount,
            reference=reference
        )

        headers = {
            'Authorization': f'Bearer {settings.FLW_SECRET_KEY}',
            'Content-Type': 'application/json'
        }
        data = {
            "tx_ref": reference,
            "amount": total_amount,
            "currency": "NGN",
            "redirect_url": request.build_absolute_uri('/payment/callback/'),
            "customer": {
                "email": email,
                "name": first_name
            },
            "customizations": {
                "title": "Basket Purchase",
                "description": "Payment for items in cart"
            }
        }
        response = requests.post(
            'https://api.flutterwave.com/v3/payments',
            json=data,
            headers=headers
        )
        response_data = response.json()
        if response_data['status'] == 'success':
            payment_link = response_data['data']['link']
            return redirect(payment_link)
        else:
            return render(request, 'payment_failed.html', {'response': response_data})
'''





