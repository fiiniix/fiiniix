from .basket import BasketManager


def basket(request):
    return{'basket': BasketManager(request)}