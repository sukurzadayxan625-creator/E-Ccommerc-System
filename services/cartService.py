from exceptions.customExceptions import (
    EmptyCartError,
    ProductNotFoundError,
    StockError,
)
from utils.helpers import nowUtc
from utils.validation import positiveInteger, validateId


class CartService:
    def __init__(self, cartsRepository, productsRepository):
        self.cartsRepository = cartsRepository
        self.productsRepository = productsRepository

    def getCart(self, customerId):
        customerId = validateId(customerId)
        cart = self.cartsRepository.getById(customerId)

        if "items" not in cart:
            cart["items"] = []

        return cart

    def addItem(self, customerId, productId, quantity=1):
        customerId = validateId(customerId)
        productId = validateId(productId)
        quantity = positiveInteger(quantity, "Quantity")

        product = self.productsRepository.getById(productId)

        if not product.get("isActive", True):
            raise ProductNotFoundError("Product was not found")

        if product.get("stock", 0) < quantity:
            raise StockError("Not enough product stock")

        cart = self.getCart(customerId)
        found = False

        for item in cart["items"]:
            if item["productId"] == productId:
                newQuantity = item["quantity"] + quantity

                if newQuantity > product.get("stock", 0):
                    raise StockError("Not enough product stock")

                item["quantity"] = newQuantity
                item["price"] = product["price"]
                found = True
                break

        if not found:
            cart["items"].append({
                "productId": productId,
                "name": product["name"],
                "price": product["price"],
                "quantity": quantity,
            })

        cart["updatedAt"] = nowUtc()
        return self.cartsRepository.update(customerId, cart)

    def updateItemQuantity(self, customerId, productId, quantity):
        customerId = validateId(customerId)
        productId = validateId(productId)
        quantity = positiveInteger(quantity, "Quantity")

        cart = self.getCart(customerId)
        product = self.productsRepository.getById(productId)

        for item in cart["items"]:
            if item["productId"] == productId:
                if quantity > product.get("stock", 0):
                    raise StockError("Not enough product stock")

                item["quantity"] = quantity
                item["price"] = product["price"]
                cart["updatedAt"] = nowUtc()
                return self.cartsRepository.update(customerId, cart)

        raise ProductNotFoundError("Product is not in the cart")

    def removeItem(self, customerId, productId):
        customerId = validateId(customerId)
        productId = validateId(productId)
        cart = self.getCart(customerId)
        originalCount = len(cart["items"])

        cart["items"] = [
            item for item in cart["items"]
            if item["productId"] != productId
        ]

        if len(cart["items"]) == originalCount:
            raise ProductNotFoundError("Product is not in the cart")

        cart["updatedAt"] = nowUtc()
        return self.cartsRepository.update(customerId, cart)

    def clearCart(self, customerId):
        customerId = validateId(customerId)
        cart = self.getCart(customerId)
        cart["items"] = []
        cart["updatedAt"] = nowUtc()
        return self.cartsRepository.update(customerId, cart)

    def getCartTotal(self, customerId):
        cart = self.getCart(customerId)
        return sum(item["price"] * item["quantity"] for item in cart["items"])

    def validateCartForCheckout(self, customerId):
        cart = self.getCart(customerId)

        if not cart["items"]:
            raise EmptyCartError("The cart is empty")

        for item in cart["items"]:
            product = self.productsRepository.getById(item["productId"])

            if not product.get("isActive", True):
                raise ProductNotFoundError("A cart product is no longer available")

            if item["quantity"] > product.get("stock", 0):
                raise StockError("Not enough product stock")

        return cart