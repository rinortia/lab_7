import pytest
from domain.entities import Order, OrderLine
from domain.value_objects import Money, OrderStatus
from decimal import Decimal

@pytest.fixture
def money():
    return Money(Decimal('10.00'))

@pytest.fixture
def order_line(money):
    return OrderLine(
        product_id="prod_1",
        product_name="Test Product",
        price=money,
        quantity=2
    )

@pytest.fixture
def order(order_line):
    order = Order(id="order_1", customer_id="cust_1")
    order.add_line(order_line)
    return order