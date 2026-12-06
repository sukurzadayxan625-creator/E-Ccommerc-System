import math
import re

from exceptions.customExceptions import (
    InsufficientStockError,
    InvalidOrderStatusError,
    ValidationError,
)


def requireText(value, label, minLength=1, maxLength=120):
    value = str(value or "").strip()

    if len(value) < minLength:
        raise ValidationError(
            f"{label} must have at least {minLength} characters."
        )

    if len(value) > maxLength:
        raise ValidationError(
            f"{label} must have no more than {maxLength} characters."
        )

    return value


def validateName(value):
    return requireText(value, "Name", 1, 80)


def validateEmail(value):
    value = requireText(value, "Email", 1, 254).lower()

    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value):
        raise ValidationError("Enter a valid email address.")

    return value


def validatePassword(value):
    value = str(value or "")

    if len(value) < 8:
        raise ValidationError("Password must be at least 8 characters.")

    if not any(char.isupper() for char in value):
        raise ValidationError("Password needs an uppercase letter.")

    if not any(char.islower() for char in value):
        raise ValidationError("Password needs a lowercase letter.")

    if not any(char.isdigit() for char in value):
        raise ValidationError("Password needs a number.")

    return value


def validateConfirmPassword(password, confirmPassword):
    if password != confirmPassword:
        raise ValidationError("Passwords do not match.")


def validateProductName(value):
    return requireText(value, "Product name", 3, 120)


def validateDescription(value):
    return requireText(value, "Description", 1, 1000)


def positiveNumber(value, label):
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{label} must be a number.")

    if not math.isfinite(number) or number <= 0:
        raise ValidationError(f"{label} must be greater than zero.")

    return number


def validatePrice(value):
    return positiveNumber(value, "Price")


def nonnegativeInteger(value, label):
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{label} must be a whole number.")

    originalValue = str(value).strip()
    if originalValue not in {str(number), f"+{number}"} or number < 0:
        raise ValidationError(
            f"{label} must be zero or a positive whole number."
        )

    return number


def validateStock(value):
    return nonnegativeInteger(value, "Stock")


def positiveInteger(value, label):
    number = nonnegativeInteger(value, label)

    if number == 0:
        raise ValidationError(f"{label} must be greater than zero.")

    return number


def validateQuantity(value):
    return positiveInteger(value, "Quantity")


def validateStockAvailability(quantity, stock):
    if quantity > stock:
        raise InsufficientStockError(
            "Requested quantity is greater than stock."
        )


def validateId(value):
    return requireText(value, "ID", 1, 100)


def validateNotEmpty(value, label):
    return requireText(value, label)


def validateOrderStatus(status, allowedStatuses):
    status = requireText(status, "Order status", 1, 30)

    if status not in allowedStatuses:
        raise InvalidOrderStatusError("Order status is not valid.")

    return status


def validateShippingAddress(value):
    return requireText(value, "Shipping address", 5, 500)