


from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from .basket import BasketManager
from shop.models import Product
from .models import *
import json


def basket_summary(request):

    return render(request, 'shop/basket/summary.html')


def basket_add(request):
    if request.POST.get('action') == 'post':
        product_id = int(request.POST.get('productid'))
        product_qty = int(request.POST.get('productqty'))

        basket_manager = BasketManager(request)
        basket_manager.add(product_id, product_qty)

        response = JsonResponse({'qty': basket_manager.get_total_items()})
        return response


def basket_update(request):
    if request.POST.get('action') == 'post':
        product_id = int(request.POST.get('productid'))
        product_qty = int(request.POST.get('productqty'))

        basket_manager = BasketManager(request)
        basket_manager.update(product_id, product_qty)

        response = JsonResponse({'qty': basket_manager.get_total_items(), 'subtotal': basket_manager.get_total_price()})
        return response


def basket_delete(request):
    if request.POST.get('action') == 'post':
        product_id = int(request.POST.get('productid'))

        basket_manager = BasketManager(request)
        basket_manager.delete(product_id)

        response = JsonResponse({'qty': basket_manager.get_total_items(), 'subtotal': basket_manager.get_total_price()})
        return response



def item_to_pay(user_id):
    basket = get_object_or_404(Basket, user_id=user_id)
    items = BasketItem.objects.filter(basket=basket).select_related("product")

    paid_items = [
        {
            'quantity': item.quantity,
            'price': str(item.price),
            'product_name': item.product.product_name,
            'manufacturer': item.product.name_of_manufaturer,
            'product_type': item.product.product_type
        }
        for item in items
    ]
    return json.dumps(paid_items)  # Return as JSON strin


def delete_after_paying(user_id):
    Basket.objects.filter(user=user_id).delete()































"""
def item_to_pay(request, user_id):
    # Retrieve the user's basket, or return a 404 error if not found
    basket = get_object_or_404(Basket, user_id=user_id)
    user = basket.user.email

    # Get all basket items related to the user's basket and fetch related product details
    items = BasketItem.objects.filter(basket=basket).select_related("product")

    paid_items = []
    for item in items:
        paid_items.append({
            'user': user,
            'quantity': item.quantity,  # Access model fields directly
            'price': item.price,
            'product_name': item.product.product_name,
            'manufacturer': item.product.name_of_manufacturer,
            'product_type': item.product.product_type  # Remove extra space
        })

    return JsonResponse({'paid_items': paid_items})
"""


'''
from django.shortcuts import get_object_or_404, render
from django.http import JsonResponse
from .basket import BasketManager
from shop.models import Product
from django.contrib import messages

def basket_summary(request):
    return render(request, "shop/basket/summary.html")

def basket_add(request):
    basket = BasketManager(request)
    if request.POST.get("action") == "post":
        product_id = int(request.POST.get("productid"))
        product_qty = int(request.POST.get("productqty"))
        product = get_object_or_404(Product, id=product_id)

        basket.add(product, product_qty)
        response = JsonResponse({"qty": basket.__len__()})
        return response

def basket_delete(request):
    basket = BasketManager(request)
    if request.POST.get("action") == "post":
        product_id = int(request.POST.get("productid"))
        product = get_object_or_404(Product, id=product_id)

        basket.delete(product)
        response = JsonResponse({"qty": basket.__len__(), "subtotal": basket.get_total_price()})
        return response

def basket_update(request):
    basket = BasketManager(request)
    if request.POST.get("action") == "post":
        product_id = int(request.POST.get("productid"))
        product_qty = int(request.POST.get("productqty"))
        product = get_object_or_404(Product, id=product_id)

        basket.update(product, product_qty)
        response = JsonResponse({"qty": basket.__len__(), "subtotal": basket.get_total_price()})
        return response


from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from .models import Product, Basket, BasketItem
from django.contrib.sessions.models import Session
from shop.models import Product
from authentication.models import User

from .basket import BasketDB


def basket_summary(request):
    if request.user.is_authenticated:
        return render(request, 'shop/basket/summary.html')
    else:
        messages.info(request, 'Please register or log in to your account.')
        return redirect('mainpage:home')

def basket_add(request):
    if request.method == "POST":
        basket = BasketDB(request)
        product = get_object_or_404(Product, id=request.POST.get("productid"))
        qty = int(request.POST.get("productqty", 1))
        basket.add(product, qty)

        response = {"subtotal": basket.get_total_price(), "qty": len(basket)}
        return JsonResponse(response)

def basket_update(request):
    if request.method == "POST":
        basket = BasketDB(request)
        product_id = request.POST.get("productid")
        qty = int(request.POST.get("productqty", 1))
        basket.update(product_id, qty)

        response = {"subtotal": basket.get_total_price(), "qty": len(basket)}
        return JsonResponse(response)

def basket_delete(request):
    if request.method == "POST":
        basket = BasketDB(request)
        product_id = request.POST.get("productid")
        basket.delete(product_id)

        response = {"subtotal": basket.get_total_price(), "qty": len(basket)}
        return JsonResponse(response)


'''



'''
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .basket import Basket
from shop.models import Product


def basket_summary(request):
    if request.user.is_authenticated:
        return render(request, 'shop/basket/summary.html')
    else:
        messages.info(request, 'Please register or log in to your account.')
        return redirect('mainpage:home')


def basket_add(request):
    basket = Basket(request)
    if request.POST.get('action') == 'post':
        product_id = int(request.POST.get('productid'))
        product_qty = int(request.POST.get('productqty'))
        product = get_object_or_404(Product, id=product_id)
        basket.add(product=product, qty=product_qty)
        response = JsonResponse({'qty': len(basket)})
        return response


def basket_delete(request):
    basket = Basket(request)
    if request.POST.get('action') == 'post':
        product_id = int(request.POST.get('productid'))
        basket.delete(product_id=product_id)

        response = JsonResponse({
            'qty': len(basket),
            'subtotal': float(basket.get_total_price())
        })
        return response


def basket_update(request):
    basket = Basket(request)
    if request.POST.get('action') == 'post':
        product_id = int(request.POST.get('productid'))
        product_qty = int(request.POST.get('productqty'))
        basket.update(product_id=product_id, qty=product_qty)

        response = JsonResponse({
            'qty': len(basket),
            'subtotal': float(basket.get_total_price())
        })
        return response
'''












'''
def basket_summary(request):
    if request.user.is_authenticated:
        return render(request, 'shop/basket/summary.html')
    else:
        messages.info(request, 'please register or login to your account')
        return redirect('mainpage:home')


def basket_add(request):
    basket= Basket(request)
    if request.POST.get('action') == 'post':
        product_id = int(request.POST.get('productid'))
        product_qty = int(request.POST.get('productqty'))
        product = get_object_or_404(Product, id=product_id)
        basket.add(product=product, qty=product_qty)
        basketqty = basket.__len__()
        response = JsonResponse({'qty':basketqty})
        return response

def basket_delete(request):
    basket = Basket(request)
    if request.POST.get('action') == 'post':
        product_id = int(request.POST.get('productid'))
        basket.delete(product_id=product_id)

        basketqty = basket.__len__()
        baskettotal = basket.get_total_price()
        response = JsonResponse({'qty': basketqty, 'subtotal': baskettotal})  # Convert Decimal to float
        return response


def basket_update(request):
    basket = Basket(request)
    if request.POST.get('action') == 'post':
        product_id = int(request.POST.get('productid'))
        product_qty = int(request.POST.get('productqty'))
        #basket.update(product=product_id, qty=product_qty)
        basket.update(product_id=product_id, qty=product_qty)

        basketqty = basket.__len__()
        baskettotal = basket.get_total_price()
        response = JsonResponse({'qty': basketqty, 'subtotal': baskettotal})  # Convert Decimal to float
        return response
'''



