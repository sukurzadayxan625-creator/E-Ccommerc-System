class StoreError(Exception):
    pass


class ValidationError(StoreError):
    pass


class NotFoundError(StoreError):
    pass


class UserNotFoundError(NotFoundError):
    pass


class ProductNotFoundError(NotFoundError):
    pass


class CategoryNotFoundError(NotFoundError):
    pass


class OrderNotFoundError(NotFoundError):
    pass


class AuthenticationError(StoreError):
    pass


class InvalidCredentialsError(AuthenticationError):
    pass


class DuplicateEmailError(ValidationError):
    pass


class StockError(StoreError):
    pass


class InsufficientStockError(StockError):
    pass


class EmptyCartError(StoreError):
    pass


class InvalidOrderStatusError(ValidationError):
    pass


class PermissionDeniedError(StoreError):
    pass


class DatabaseError(StoreError):
    pass