from dataclasses import dataclass
from typing import Tuple
from .interfaces import OrderRepository, PaymentGateway
from domain.entities import Order
from domain.value_objects import OrderStatus
from domain.exceptions import *

@dataclass
class PaymentResult:
    success: bool
    order_id: str
    message: str

class PayOrderUseCase:
    def __init__(
        self,
        order_repository: OrderRepository,
        payment_gateway: PaymentGateway
    ):
        self.order_repository = order_repository
        self.payment_gateway = payment_gateway
    
    def execute(self, order_id: str) -> PaymentResult:       
        order = self.order_repository.get_by_id(order_id)
        if not order:
            return PaymentResult(
                success=False,
                order_id=order_id,
                message="Order not found"
            )
        
        try:
            self._validate_order_can_be_paid(order)
            
            payment_success = self.payment_gateway.charge(
                order_id=order_id,
                amount=order.total_amount
            )
                       
            if not payment_success:
                return PaymentResult(
                    success=False,
                    order_id=order_id,
                    message="Payment gateway declined"
                )
                        
            order.pay()
                        
            self.order_repository.save(order)
            
            return PaymentResult(
                success=True,
                order_id=order_id,
                message="Payment successful"
            )
            
        except DomainException as e:
            return PaymentResult(
                success=False,
                order_id=order_id,
                message=str(e)
            )
    
    def _validate_order_can_be_paid(self, order: Order) -> None:    
     
        if not order.lines:
            raise EmptyOrderException("Cannot pay empty order")
                
        if order.status == OrderStatus.PAID:
            raise OrderAlreadyPaidException("Order already paid")