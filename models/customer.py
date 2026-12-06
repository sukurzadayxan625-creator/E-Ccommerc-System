from models.cart import Cart
from models.user import User


class Customer(User):
    def __init__(
        self,
        id,
        name,
        surname,
        email,
        passwordHash,
        createdAt,
        isBlocked=False,
        cart=None,
    ):
        super().__init__(
            id,
            name,
            surname,
            email,
            passwordHash,
            "customer",
            createdAt,
            isBlocked,
        )
        self.cart = cart if cart else Cart(id)

    def getDashboard(self):
        return {
            "role": "customer",
            "message": "Customer dashboard",
            "cartTotal": self.cart.total,
        }

    def viewProducts(self, productService):
        return productService.listActive()

    def searchProducts(self, productService, query):
        return productService.search(query)

    def addToCart(self, product, quantity):
        return self.cart.addItem(product, quantity)

    def removeFromCart(self, productId):
        return self.cart.removeItem(productId)

    def checkout(self, orderService, shippingAddress):
        return orderService.checkout(self, shippingAddress)

    def viewOrders(self, orderService):
        return orderService.listForUser(self)

    def toDict(self):
        return {
            **super().toDict(),
            "cart": self.cart.toDict(),
        }