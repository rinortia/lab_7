class DomainException(Exception):
    pass

class OrderAlreadyPaidException(DomainException):
    pass

class EmptyOrderException(DomainException):
    pass

class OrderModificationException(DomainException):
    pass