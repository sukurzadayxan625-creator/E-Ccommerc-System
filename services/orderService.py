from exceptions.customExceptions import (
    InvalidOrderStatusError,
    OrderNotFoundError,
)
from utils.helpers import newId, nowUtc
from utils.validation import requireText, validateId


class OrderService:
    def __init__(
        self,
        ordersRepository,
        productsRepository,
        cartsRepository,
        cartService,
    ):
        self.ordersRepository = ordersRepository
        self.productsRepository = productsRepository
        self.cartsRepository = cartsRepository
        self.cartService = cartService

    def checkout(self, customerId, shippingAddress):
        customerId = validateId(customerId)
        shippingAddress = requireText(
            shippingAddress,
            "Shipping address",
            5,
            300,
        )

        cart = self.cartService.validateCartForCheckout(customerId)
        orderItems = []
        total = 0

        for cartItem in cart["items"]:
            product = self.productsRepository.getById(cartItem["productId"])
            quantity = cartItem["quantity"]
            price = product["price"]

            product["stock"] -= quantity
            product["updatedAt"] = nowUtc()
            self.productsRepository.update(product["id"], product)

            orderItems.append({
                "productId": product["id"],
                "name": product["name"],
                "price": price,
                "quantity": quantity,
            })
            total += price * quantity

        order = {
            "id": newId(),
            "customerId": customerId,
            "items": orderItems,
            "total": round(total, 2),
            "shippingAddress": shippingAddress,
            "status": "pending",
            "createdAt": nowUtc(),
            "updatedAt": nowUtc(),
        }

        savedOrder = self.ordersRepository.add(order)
        cart["items"] = []
        cart["updatedAt"] = nowUtc()
        self.cartsRepository.update(customerId, cart)

        return savedOrder

    def getOrder(self, orderId):
        orderId = validateId(orderId)
        return self.ordersRepository.getById(orderId)

    def getCustomerOrders(self, customerId):
        customerId = validateId(customerId)

        return [
            order
            for order in self.ordersRepository.getAll()
            if order.get("customerId") == customerId
        ]

    def getAllOrders(self):
        return self.ordersRepository.getAll()

    def updateOrderStatus(self, orderId, newStatus):
        orderId = validateId(orderId)
        newStatus = requireText(newStatus, "Order status", 3, 30).lower()
        allowedStatuses = {
            "pending",
            "processing",
            "shipped",
            "delivered",
            "cancelled",
        }

        if newStatus not in allowedStatuses:
            raise InvalidOrderStatusError("Invalid order status")

        order = self.ordersRepository.getById(orderId)
        order["status"] = newStatus
        order["updatedAt"] = nowUtc()
        return self.ordersRepository.update(orderId, order)

    def cancelOrder(self, orderId, customerId):
        orderId = validateId(orderId)
        customerId = validateId(customerId)
        order = self.ordersRepository.getById(orderId)

        if order.get("customerId") != customerId:
            raise OrderNotFoundError("Order was not found")

        if order.get("status") not in {"pending", "processing"}:
            raise InvalidOrderStatusError("This order cannot be cancelled")

        for item in order["items"]:
            product = self.productsRepository.getById(item["productId"])
            product["stock"] += item["quantity"]
            product["updatedAt"] = nowUtc()
            self.productsRepository.update(product["id"], product)

        order["status"] = "cancelled"
        order["updatedAt"] = nowUtc()
        return self.ordersRepository.update(orderId, order)