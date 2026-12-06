from models.orderitem import OrderItem
from utils.helpers import nowUtc


class Order:
    def __init__(
        self,
        id,
        customerId,
        items,
        shippingAddress,
        status="Pending",
        orderDate=None,
    ):
        self.id = id
        self.customerId = customerId
        self.items = [
            item if isinstance(item, OrderItem) else OrderItem.fromDict(item)
            for item in items
        ]
        self.shippingAddress = shippingAddress
        self.status = status
        self.orderDate = orderDate or nowUtc()

    @property
    def totalPrice(self):
        return round(sum(item.subtotal for item in self.items), 2)

    def toDict(self):
        return {
            "id": self.id,
            "customerId": self.customerId,
            "items": [item.toDict() for item in self.items],
            "totalPrice": self.totalPrice,
            "orderDate": self.orderDate,
            "status": self.status,
            "shippingAddress": self.shippingAddress,
        }

    @classmethod
    def fromDict(cls, data):
        return cls(
            data["id"],
            data["customerId"],
            data.get("items", []),
            data["shippingAddress"],
            data.get("status", "Pending"),
            data.get("orderDate"),
        )