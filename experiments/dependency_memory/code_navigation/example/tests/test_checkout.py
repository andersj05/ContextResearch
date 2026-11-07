from shop.api import submit_order
from shop.checkout import preview
from shop.pricing import total, validate_quantity


def test_total():
    assert total(10, 2) == 22


def test_preview():
    assert preview(10, 2) == 22


def test_submit_order():
    assert submit_order(10, 2)['amount'] == 22


def test_invalid_quantity():
    try:
        validate_quantity(0)
    except ValueError:
        return
    raise AssertionError('invalid quantity accepted')
