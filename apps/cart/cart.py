from decimal import Decimal
from django.conf import settings
from apps.products.models import Product

class Cart:
    def __init__(self, request):
        self.session = request.session
        cart = self.session.get(settings.SESSION_COOKIE_NAME + '_cart')
        if not cart:
            cart = self.session[settings.SESSION_COOKIE_NAME + '_cart'] = {}
        self.cart = cart

    def add(self, product, quantity=1, override_quantity=False):
        product_id = str(product.id)
        if product_id not in self.cart:
            self.cart[product_id] = {'quantity': 0, 'price': str(product.get_price())}

        if override_quantity:
            self.cart[product_id]['quantity'] = quantity
        else:
            self.cart[product_id]['quantity'] += quantity

        self.cart[product_id]['price'] = str(product.get_price())
        self.save()

    def save(self):
        self.session.modified = True

    def remove(self, product):
        product_id = str(product.id)
        if product_id in self.cart:
            del self.cart[product_id]
            self.save()

    def __iter__(self):
        product_ids = self.cart.keys()
        products = Product.objects.filter(id__in=product_ids)
        cart = {product_id: dict(item) for product_id, item in self.cart.items()}

        for product in products:
            item = cart[str(product.id)]
            item['product'] = product
            item['price'] = str(product.get_price())

        for item in cart.values():
            price = Decimal(str(item['price']))
            item['price'] = price
            item['total_price'] = price * item['quantity']
            yield item

    def __len__(self):
        return sum(item['quantity'] for item in self.cart.values())

    def get_total_price(self):
        return sum(Decimal(item['price']) * item['quantity'] for item in self.cart.values())

    def clear(self):
        del self.session[settings.SESSION_COOKIE_NAME + '_cart']
        self.save()
