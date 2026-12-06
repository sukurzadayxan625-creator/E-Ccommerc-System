class OrderItem:
    def __init__(self, productId, productName, unitPrice, quantity):
        self.productId = productId
        self.productName = productName
        self.unitPrice = unitPrice
        self.quantity = quantity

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