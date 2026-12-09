from exceptions.customExceptions import InvalidOrderStatusError, OrderNotFoundError, ProductNotFoundError, StockError
from models.order import Order
from models.orderitem import OrderItem
from utils.helpers import newId, nowUtc
from utils.validation import requireText, validateId


class OrderService:
    allowedTransitions = {
        "Pending": {"Confirmed", "Cancelled"},
        "Confirmed": {"Processing", "Cancelled"},
        "Processing": {"Shipped"},
        "Shipped": {"Delivered"},
        "Delivered": set(),
        "Cancelled": set(),
    }

    def __init__(self, ordersRepository, productsRepository, cartsRepository, cartService):
        self.ordersRepository = ordersRepository
        self.productsRepository = productsRepository
        self.cartsRepository = cartsRepository
        self.cartService = cartService

    def checkout(self, customerId, shippingAddress):
        customerId = validateId(customerId)
        shippingAddress = requireText(shippingAddress, "Shipping address", 5, 300)
        cart = self.cartService.validateCartForCheckout(customerId)
        productRows = []
        for item in cart.items:
            product = self.productsRepository.getById(item.productId)
            if not product or not product.get("isActive", True):
                raise ProductNotFoundError("A cart product is unavailable")
            if item.quantity > product["stock"]:
                raise StockError("Not enough product stock")
            productRows.append((item, product))
        items = [OrderItem(product["id"], product["name"], product["price"], item.quantity) for item, product in productRows]
        order = Order(newId(), customerId, items, shippingAddress)
        saved = self.ordersRepository.add(order.toDict())
        for item, product in productRows:
            product["stock"] -= item.quantity
            product["updatedAt"] = nowUtc()
            self.productsRepository.update(product["id"], product)
        cart.clear()
        self.cartsRepository.update(customerId, cart.toDict())
        return saved

    def getOrder(self, orderId):
        order = self.ordersRepository.getById(validateId(orderId))
        if order is None:
            raise OrderNotFoundError("Order was not found")
        return order

    def getCustomerOrders(self, customerId):
        customerId = validateId(customerId)
        return [order for order in self.ordersRepository.getAll() if order.get("customerId") == customerId]

    def getAllOrders(self):
        return self.ordersRepository.getAll()

    def filterOrdersByStatus(self, status):
        status = requireText(status, "Order status", 1, 30).title()
        return [order for order in self.getAllOrders() if order.get("status") == status]

    def updateOrderStatus(self, orderId, newStatus):
        order = self.getOrder(orderId)
        newStatus = requireText(newStatus, "Order status", 3, 30).title()
        if newStatus not in self.allowedTransitions.get(order.get("status"), set()):
            raise InvalidOrderStatusError("That order status change is not allowed")
        if newStatus == "Cancelled":
            self._restoreStock(order)
        order["status"] = newStatus
        order["updatedAt"] = nowUtc()
        return self.ordersRepository.update(order["id"], order)

    def _restoreStock(self, order):
        for item in order["items"]:
            product = self.productsRepository.getById(item["productId"])
            if product:
                product["stock"] += item["quantity"]
                product["updatedAt"] = nowUtc()
                self.productsRepository.update(product["id"], product)

    def cancelOrder(self, orderId, customerId):
        order = self.getOrder(orderId)
        if order.get("customerId") != validateId(customerId):
            raise OrderNotFoundError("Order was not found")
        return self.updateOrderStatus(orderId, "Cancelled")

