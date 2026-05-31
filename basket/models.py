

from django.db import models
from django.conf import settings
from shop.models import Product
from decimal import Decimal
#from django.contrib.auth.models import User
from authentication.models import User
from django.utils import timezone
#from payment.models import Payments

class Basket(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    session_id = models.CharField(max_length=40, null=True, blank=True)
    created_at = models.DateTimeField( default=timezone.now)

    def __str__(self):
        return f"Basket {self.id} - User: {self.user if self.user else 'Guest'}"

    def get_total_items(self):
        return sum(item.quantity for item in self.basket_items.all())


class BasketItem(models.Model):
    basket = models.ForeignKey(Basket, related_name="basket_items", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        unique_together = ('basket', 'product')

    def get_total_price(self):
        return self.price * self.quantity

    def __str__(self):
        return f"{self.quantity} of {self.product.name}"


'''
class PaidItem(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.RESTRICT, null=False, blank=False)
    product = models.TextField(blank=False)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    paid_at = models.DateTimeField( default=timezone.now)
    payment = models.ForeignKey(Payments, on_delete=models.RESTRICT, related_name="paid_items")

    def __str__(self):
        return f"{self.quantity} of {self.product.name}"
'''