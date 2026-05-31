

from django.urls import path
from .views import *

app_name = 'payment'

urlpatterns = [
    path('flw-initiate-payment/', FlwInitiatePaymentView.as_view(), name='flw_initiate_payment'),
    path('flw-payment/callback/', PaymentCallbackView.as_view(), name='flw_payment_callback'),
    path('payment/pay-with-flutterwave/', flw_payment_data, name='flw_total_amount'),
    path('payment/pay-with-paystack/', paystack_payment_data, name='paystack_total_amount'),
    path('paystack-initialize/', paystack_initialize_payment, name='paystack_initialize_payment'),
    path('paystack-verify/', paystack_verify_payment, name='paystack_verify_payment'),
]
