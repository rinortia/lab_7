from dataclasses import dataclass, field
from typing import List
from decimal import Decimal
from .value_objects import Money, OrderStatus
from .exceptions import *

@dataclass
class OrderLine:
    product_id: str
    product_name: str
    price: Money
    quantity: int
    
    @property
    def subtotal(self) -> Money:
        return Money(self.price.amount * Decimal(self.quantity))

@dataclass
class Order:
    id: str
    customer_id: str
    status: OrderStatus = OrderStatus.PENDING
    lines: List[OrderLine] = field(default_factory=list)
    
    def __post_init__(self):
        self._validate()
    
    def _validate(self):        
        if self.total_amount != self._calculate_total():
            raise ValueError("Total amount mismatch")
    
    def add_line(self, line: OrderLine):
        if self.status == OrderStatus.PAID:
            raise OrderModificationException("Cannot modify paid order")
        self.lines.append(line)
        self._validate()
    
    def remove_line(self, product_id: str):
        if self.status == OrderStatus.PAID:
            raise OrderModificationException("Cannot modify paid order")
        self.lines = [line for line in self.lines if line.product_id != product_id]
        self._validate()
    
    def _calculate_total(self) -> Money:
        if not self.lines:
            return Money(Decimal('0'))
        total = Money(Decimal('0'))
        for line in self.lines:
            total = total + line.subtotal
        return total
    
    @property
    def total_amount(self) -> Money:
        return self._calculate_total()
    
    def pay(self):        
        if not self.lines:
            raise EmptyOrderException("Cannot pay empty order")
                
        if self.status == OrderStatus.PAID:
            raise OrderAlreadyPaidException("Order already paid")
        
        self.status = OrderStatus.PAID