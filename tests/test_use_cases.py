import pytest
from application.use_cases import PayOrderUseCase, PaymentResult
from infrastructure.repositories import InMemoryOrderRepository
from infrastructure.payment_gateways import FakePaymentGateway
from domain.entities import Order, OrderLine
from domain.value_objects import Money
from decimal import Decimal

def test_successful_payment():    
    repo = InMemoryOrderRepository()
    gateway = FakePaymentGateway(should_succeed=True)
    use_case = PayOrderUseCase(repo, gateway)
    
    order = Order(id="order_1", customer_id="cust_1")
    order.add_line(OrderLine("p1", "Product", Money(Decimal('10.00')), 2))
    repo.save(order)
        
    result = use_case.execute("order_1")
        
    assert result.success == True
    assert result.order_id == "order_1"
    assert repo.get_by_id("order_1").status.name == "PAID"
    assert len(gateway.charges) == 1

def test_payment_fails_on_empty_order():
    repo = InMemoryOrderRepository()
    gateway = FakePaymentGateway()
    use_case = PayOrderUseCase(repo, gateway)
    
    order = Order(id="order_1", customer_id="cust_1")
    repo.save(order)
    
    result = use_case.execute("order_1")
    
    assert result.success == False
    assert "empty" in result.message.lower()

def test_cannot_pay_already_paid_order():
    repo = InMemoryOrderRepository()
    gateway = FakePaymentGateway()
    use_case = PayOrderUseCase(repo, gateway)
    
    order = Order(id="order_1", customer_id="cust_1")
    order.add_line(OrderLine("p1", "Product", Money(Decimal('10.00')), 1))
    order.pay()  
    repo.save(order)
    
    result = use_case.execute("order_1")
    
    assert result.success == False
    assert "already" in result.message.lower()

def test_payment_gateway_declined():
    repo = InMemoryOrderRepository()
    gateway = FakePaymentGateway(should_succeed=False)  
    use_case = PayOrderUseCase(repo, gateway)
    
    order = Order(id="order_1", customer_id="cust_1")
    order.add_line(OrderLine("p1", "Product", Money(Decimal('10.00')), 1))
    repo.save(order)
    
    result = use_case.execute("order_1")
    
    assert result.success == False
    assert "declined" in result.message.lower()
    assert repo.get_by_id("order_1").status.name == "PENDING"  