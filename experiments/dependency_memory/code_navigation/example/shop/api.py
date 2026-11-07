from .checkout import checkout


def submit_order(price, quantity):
    return checkout(price, quantity)
