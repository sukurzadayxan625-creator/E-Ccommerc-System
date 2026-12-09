from models.cart import Cart
from models.user import User


class Customer(User):
    def __init__(self, id, name, surname, email, passwordHash, createdAt, isBlocked=False, cart=None):
        super().__init__(id, name, surname, email, passwordHash, "customer", createdAt, isBlocked)
        self.cart = cart if cart else Cart(id)

    def getDashboard(self):
        return {"role": "customer", "message": "Customer dashboard", "cartTotal": self.cart.total}

    def viewProducts(self, productService):
        return productService.getAllProducts()

    def searchProducts(self, productService, query):
        return productService.searchProducts(query)

    def addToCart(self, cartService, productId, quantity=1):
        return cartService.addItem(self.id, productId, quantity)

    def removeFromCart(self, cartService, productId):
        return cartService.removeItem(self.id, productId)

    def checkout(self, orderService, shippingAddress):
        return orderService.checkout(self.id, shippingAddress)

    def viewOrders(self, orderService):
        return orderService.getCustomerOrders(self.id)

    def toDict(self):
        return {**super().toDict(), "cart": self.cart.toDict()}

