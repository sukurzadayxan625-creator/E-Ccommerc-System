from exceptions.customExceptions import NotFoundError, StockError
from utils.validation import positiveInteger


class CartItem:
    def __init__(self, productId, productName, unitPrice, quantity):
        self.productId = productId
        self.productName = productName
        self.unitPrice = unitPrice
        self.quantity = positiveInteger(quantity, "Quantity")

    @property
    def subtotal(self):
        return round(self.unitPrice * self.quantity, 2)

    def toDict(self):
        return {
            "productId": self.productId,
            "productName": self.productName,
            "unitPrice": self.unitPrice,
            "quantity": self.quantity,
            "subtotal": self.subtotal,
        }

    @classmethod
    def fromDict(cls, data):
        return cls(
            data["productId"],
            data["productName"],
            data["unitPrice"],
            data["quantity"],
        )


class Cart:
    def __init__(self, customerId, items=None):
        self.customerId = customerId
        self.items = [
            item if isinstance(item, CartItem) else CartItem.fromDict(item)
            for item in (items or [])
        ]

    @property
    def total(self):
        return round(sum(item.subtotal for item in self.items), 2)

    def addItem(self, product, quantity):
        quantity = positiveInteger(quantity, "Quantity")
        if not product.isActive:
            raise NotFoundError("Product is not active.")

        item = next(
            (
                cartItem
                for cartItem in self.items
                if cartItem.productId == product.id
            ),
            None,
        )

        totalQuantity = quantity + (item.quantity if item else 0)
        if totalQuantity > product.stock:
            raise StockError("Requested quantity is greater than stock.")

        if item:
            item.quantity = totalQuantity
        else:
            self.items.append(
                CartItem(
                    product.id,
                    product.name,
                    product.price,
                    quantity,
                )
            )

    def updateQuantity(self, productId, quantity, availableStock):
        if quantity == 0:
            self.removeItem(productId)
            return

        quantity = positiveInteger(quantity, "Quantity")
        if quantity > availableStock:
            raise StockError("Requested quantity is greater than stock.")

        item = next(
            (
                cartItem
                for cartItem in self.items
                if cartItem.productId == productId
            ),
            None,
        )
        if not item:
            raise NotFoundError("Cart item was not found.")

        item.quantity = quantity

    def removeItem(self, productId):
        oldLength = len(self.items)
        self.items = [
            item
            for item in self.items
            if item.productId != productId
        ]
        if len(self.items) == oldLength:
            raise NotFoundError("Cart item was not found.")

    def clear(self):
        self.items = []

    def toDict(self):
        return {
            "customerId": self.customerId,
            "items": [item.toDict() for item in self.items],
        }

    @classmethod
    def fromDict(cls, data):
        return cls(data["customerId"], data.get("items", []))