from .pricing import total as order_total


def checkout(price, quantity):
    """Build the amount to charge for an order."""
    return {'amount': order_total(price, quantity), 'state': 'ready'}


def preview(price, quantity):
    """Preview an order using the same pricing rules as checkout."""
    return order_total(price, quantity)


def render_receipt(order):
    return 'Amount: ' + str(order['amount'])
