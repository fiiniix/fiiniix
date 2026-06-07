

from django.db import models
from authentication.models import User
from basket.models import *
import uuid
import json




class Payments(models.Model):
    PAYMENT_STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('initialized', 'Initialized'),
        ('success', 'Success'),
        ('successful', 'Successful'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    )

    LOGISTICS_STATUS_CHOICES = (
        ('not_started', 'Not Started'),
        ('processing', 'Processing'),
        ('packed', 'Packed'),
        ('dispatched', 'Dispatched'),
        ('in_transit', 'In Transit'),
        ('delivered', 'Delivered'),
        ('returned', 'Returned'),
        ('cancelled', 'Cancelled'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    email = models.EmailField()
    basket_item = models.TextField(blank=False)  # Stores JSON string
    first_name = models.CharField(max_length=50, blank=True, null=True)
    payment_company_use = models.CharField(max_length=50, blank=True, null=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    refs_pay = models.CharField(unique=True, max_length=50, blank=True, null=True, editable=False)
    reference = models.UUIDField(unique=True, default=uuid.uuid4, editable=False)
    status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending')
    logistics_status = models.CharField(max_length=20, choices=LOGISTICS_STATUS_CHOICES, default='not_started')
    courier_name = models.CharField(max_length=100, blank=True, null=True)
    tracking_number = models.CharField(max_length=100, blank=True, null=True)
    tracking_url = models.URLField(blank=True, null=True)
    delivery_address = models.TextField(blank=True, null=True)
    staff_note = models.TextField(blank=True, null=True)
    dispatched_at = models.DateTimeField(blank=True, null=True)
    delivered_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - {self.reference}"

    def get_basket_items(self):
        """Return basket items as a Python object"""
        if not self.basket_item:
            return []

        try:
            return json.loads(self.basket_item)
        except json.JSONDecodeError:
            return []


