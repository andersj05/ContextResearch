"""Small authored example for inspecting navigation results."""
TAX_RATE = 0.10


def validate_quantity(quantity):
    """Reject nonpositive quantities before calculating a price."""
    if quantity <= 0:
        raise ValueError('quantity must be positive')
    return quantity


def subtotal(price, quantity):
    return price * validate_quantity(quantity)


def total(price, quantity):
    """Calculate an order total including the configured tax rate."""
    return subtotal(price, quantity) * (1 + TAX_RATE)
