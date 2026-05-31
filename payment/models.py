

from django.db import models
from authentication.models import User
from basket.models import *
import uuid




class Payments(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    email = models.EmailField()
    basket_item = models.TextField(blank=False)  # Stores JSON string
    first_name = models.CharField(max_length=50, blank=True, null=True)
    payment_company_use = models.CharField(max_length=50, blank=True, null=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    refs_pay = models.CharField(unique=True, max_length=50, blank=True, null=True, editable=False)
    reference = models.UUIDField(unique=True, default=uuid.uuid4, editable=False)
    status = models.CharField(max_length=20, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - {self.reference}"

    def get_basket_items(self):
        """Return basket items as a Python object"""
        return json.loads(self.basket_item) if self.basket_item else []


