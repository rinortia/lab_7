from decimal import Decimal
from domain.entities import Order, OrderLine
from domain.value_objects import Money
from infrastructure.repositories import InMemoryOrderRepository
from infrastructure.payment_gateways import FakePaymentGateway
from application.use_cases import PayOrderUseCase

# Создаем заказ
order = Order(id="order_123", customer_id="customer_456")
order.add_line(OrderLine(
    product_id="prod_1",
    product_name="Laptop",
    price=Money(Decimal('999.99')),
    quantity=1
))
order.add_line(OrderLine(
    product_id="prod_2",
    product_name="Mouse",
    price=Money(Decimal('29.99')),
    quantity=2
))

print(f"Order total: {order.total_amount.amount}")

# Настройка системы
repo = InMemoryOrderRepository()
repo.save(order)

gateway = FakePaymentGateway(should_succeed=True)
use_case = PayOrderUseCase(repo, gateway)

# Оплата заказа
result = use_case.execute("order_123")

print(f"Payment successful: {result.success}")
print(f"Message: {result.message}")