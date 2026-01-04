from application.interfaces import PaymentGateway
from domain.value_objects import Money

class FakePaymentGateway(PaymentGateway):
    def __init__(self, should_succeed: bool = True):
        self.should_succeed = should_succeed
        self.charges = []  
    
    def charge(self, order_id: str, amount: Money) -> bool:
        self.charges.append((order_id, amount))
        return self.should_succeed