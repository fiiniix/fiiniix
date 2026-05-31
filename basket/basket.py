

from shop.models import Product
from .models import Basket, BasketItem
from decimal import Decimal
from django.db.models import F


class BasketManager:
    def __init__(self, request):
        self.request = request
        self.session = request.session
        self.user = request.user if request.user.is_authenticated else None
        self.basket = self.get_or_create_basket()

    def __iter__(self):
        items = BasketItem.objects.filter(basket=self.basket).select_related("product")
        for item in items:
            yield {
                "product": item.product,
                "qty": item.quantity,
                "price": item.price,

            }


    def __len__(self):
        return sum(item.quantity for item in BasketItem.objects.filter(basket=self.basket))

    def get_or_create_basket(self):
        if self.user:
            basket, _ = Basket.objects.get_or_create(user=self.user)
        else:
            session_id = self.session.session_key
            if not session_id:
                self.session.create()
                session_id = self.session.session_key
            basket, _ = Basket.objects.get_or_create(session_id=session_id, user=None)
        return basket

    def add(self, product_id, qty):
        product = Product.objects.get(id=product_id)
        basket_item, created = BasketItem.objects.get_or_create(
            basket=self.basket, product=product, defaults={'quantity': qty, 'price': product.sell_price}
        )
        if not created:
            basket_item.quantity = F('quantity') + qty
            basket_item.save()

    def update(self, product_id, qty):
        basket_item = BasketItem.objects.filter(basket=self.basket, product_id=product_id).first()
        if basket_item:
            basket_item.quantity = qty
            basket_item.save()

    def delete(self, product_id):
        BasketItem.objects.filter(basket=self.basket, product_id=product_id).delete()

    def get_total_price(self):
        return sum(item.get_total_price() for item in BasketItem.objects.filter(basket=self.basket))

    def get_total_items(self):
        return self.basket.get_total_items()

    def get_items(self):
        return self.basket.basket_items.all()




































'''
from shop.models import Product
from decimal import Decimal
from .models import Basket, BasketItem
from django.contrib.sessions.models import Session

class BasketManager:
    def __init__(self, request):
        self.request = request
        self.user = request.user if request.user.is_authenticated else None
        self.session_id = request.session.session_key or self.create_session()
        self.basket = self.get_or_create_basket()

    def create_session(self):
        self.request.session.save()
        return self.request.session.session_key

    def get_or_create_basket(self):
        if self.user:
            basket, created = Basket.objects.get_or_create(user=self.user)
        else:
            basket, created = Basket.objects.get_or_create(session_id=self.session_id)
        return basket

    def add(self, product, qty):
        item, created = BasketItem.objects.get_or_create(
            basket=self.basket, product=product, defaults={"quantity": qty, "price": product.price}
        )
        if not created:
            item.quantity += qty
            item.save()

    def __iter__(self):
        items = BasketItem.objects.filter(basket=self.basket).select_related("product")
        for item in items:
            yield {
                "product": item.product,
                "qty": item.quantity,
                "price": item.price,
                "total_price": item.total_price(),
            }

    def __len__(self):
        return sum(item.quantity for item in BasketItem.objects.filter(basket=self.basket))

    def update(self, product, qty):
        item = BasketItem.objects.filter(basket=self.basket, product=product).first()
        if item:
            item.quantity = qty
            item.save()

    def delete(self, product):
        BasketItem.objects.filter(basket=self.basket, product=product).delete()

    def get_total_price(self):
        return sum(item.total_price() for item in BasketItem.objects.filter(basket=self.basket))





from basket.models import Basket, BasketItem
from shop.models import Product
from decimal import Decimal
from django.contrib.auth import get_user_model
#from django.contrib.sessions.models import Session

User = get_user_model()

class BasketDB:
    def __init__(self, request):
        self.user = request.user
        self.session = request.session
        if request.user.is_authenticated:
            basket, created = Basket.objects.get_or_create(user=self.user)
        else:
            session_key = self.session.get('skey')
            if 'skey' not in request.session:
                session = self.session['skey']={}
            basket, created = Basket.objects.get_or_create(session=session)
        return basket

    def add(self, product, qty):
        """Add a product to the basket or update its quantity."""
        if not self.basket:
            return

        item, created = BasketItem.objects.get_or_create(
            basket=self.basket, product=product,
            defaults={"qty": qty, "price": product.price}
        )

        if not created:
            item.qty += int(qty)
            item.save()

    def __iter__(self):
        """Return items in the basket with product details."""
        if not self.basket:
            return iter([])

        items = self.basket.items.select_related("product")
        for item in items:
            yield {
                "product": {
                    "id": item.product.id,
                    "name": item.product.product_name,
                    "price": float(item.product.price),
                    "image_url": item.product.image.url if item.product.image else None
                },
                "qty": item.qty,
                "price": item.price,
                "total_price": item.get_total_price(),
            }

    def __len__(self):
        """Return total quantity of items in the basket."""
        return self.basket.__len__() if self.basket else 0

    def update(self, product_id, qty):
        """Update quantity of an item in the basket."""
        if not self.basket:
            return

        try:
            item = self.basket.items.get(product_id=product_id)
            item.qty = qty
            item.save()
        except BasketItem.DoesNotExist:
            pass

    def delete(self, product_id):
        """Remove an item from the basket."""
        if not self.basket:
            return

        try:
            item = self.basket.items.get(product_id=product_id)
            item.delete()
        except BasketItem.DoesNotExist:
            pass

    def get_total_price(self):
        """Calculate total price of basket items."""
        return self.basket.get_total_price() if self.basket else Decimal(0)



from shop.models import Product
from decimal import Decimal


class Basket:

    #A base Basket class, providing some default behaviors that can be inherited or overridden.


    def __init__(self, request):
        self.session = request.session
        basket = self.session.get('skey')
        if not basket:
            basket = self.session['skey'] = {}
        self.basket = basket

    def add(self, product, qty):

        #Add and update the user's basket session data.

        product_id = str(product.id)

        if product_id not in self.basket:
            self.basket[product_id] = {'price': str(product.price), 'qty': int(qty)}
        else:
            self.basket[product_id]['qty'] += int(qty)

        self.save()

    def __iter__(self):

        #Collect the product_id in the session data to query the database and return products.

        product_ids = self.basket.keys()
        products = Product.objects.filter(id__in=product_ids)
        basket = self.basket.copy()

        for product in products:
            basket[str(product.id)]['product'] = {
                'id': product.id,
                'name': product.product_name,
                'price': float(product.price),
                'image_url': product.image.url if product.image else None
            }

        for item in basket.values():
            item['price'] = Decimal(item['price'])
            item['total_price'] = item['price'] * item['qty']
            yield item

    def __len__(self):

        #Count the number of items in the basket.

        return sum(item['qty'] for item in self.basket.values())

    def update(self, product_id, qty):

        #Update values in session data.

        product_id = str(product_id)
        if product_id in self.basket:
            self.basket[product_id]['qty'] = qty
        self.save()

    def get_total_price(self):

        #Calculate the total price of items in the basket.

        return sum(Decimal(item['price']) * item['qty'] for item in self.basket.values())

    def delete(self, product_id):

        #Delete item from session data.

        product_id = str(product_id)
        if product_id in self.basket:
            del self.basket[product_id]
            self.save()

    def save(self):

        #Mark the session as modified to ensure it is saved.

        self.session.modified = True
'''




'''
from shop.models import Product
from decimal import Decimal


class Basket():
    #a base Basket class, provideing some defalut behaviours that can be inherited or overrided

    def __init__(self, request):
        self.session = request.session
        basket = self.session.get('skey')
        if 'skey' not in request.session:
            basket = self.session['skey']={}
        self.basket = basket

    def add(self, product, qty):

            #adding and updating the users basket session data

        product_id = product.id

        if product_id not in self.basket:
            self.basket[product_id] = {'price': str(product.price), 'qty' :int(qty)}

        self.session.modified = True # to save seesion in the DB


    def __iter__(self):
        """
        Collect the product_id in the session data to query the database
        and return products
        """
        product_ids = self.basket.keys()
        products = Product.products.filter(id__in=product_ids)
        basket = self.basket.copy()

        for product in products:
            basket[str(product.id)]['product'] = {
                'id': product.id,
                'name': product.product_name,
                'price': float(product.price),  # Ensure price is stored as a float
                'image_url': product.image.url if product.image else None
            }

        """
        for item in basket.values():
            item['price'] = Decimal(item['price'])
            item['total_price'] = item['price'] * item['qty']
            yield item
        """
        for item in basket.values():
            item['price'] = float(item['price'])  # Convert Decimal to float
            item['total_price'] = item['price'] * item['qty']
            yield item


    def __len__(self):

        return sum(item['qty'] for item in self.basket.values())


    def update(self, product_id, qty):
        """
        Update values in session data
        """
        product_id = str(product_id)
        if product_id in self.basket:
            self.basket[product_id]['qty'] = qty
        self.save()

    def get_total_price(self):
        return sum(Decimal(item['price']) * item['qty'] for item in self.basket.values())

    def delete(self, product):
        """
        Delete item from session data
        """
        product_id = str(product_id)

        if product_id in self.basket:
            del self.basket[product_id]
            print(product_id)
            self.save()

    def save(self):
        self.session.modified = True

'''



"""
Code in this file has been inspried/reworked from other known works. Plese ensure that
the License below is included in any of your work that is directly copied from
this source file.

MIT License

Copyright (c) 2019 Packt

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""
