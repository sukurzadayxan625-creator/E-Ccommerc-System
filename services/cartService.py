from exceptions.customExceptions import EmptyCartError, ProductNotFoundError, StockError
from models.cart import Cart
from models.product import Product
from utils.validation import positiveInteger, validateId


class CartService:
    def __init__(self, cartsRepository, productsRepository):
        self.cartsRepository = cartsRepository
        self.productsRepository = productsRepository

    def getCart(self, customerId):
        customerId = validateId(customerId)
        data = self.cartsRepository.getById(customerId)
        if data is None:
            data = {"customerId": customerId, "items": []}
            self.cartsRepository.add(data)
        return Cart.fromDict(data)

    def saveCart(self, cart):
        return self.cartsRepository.update(cart.customerId, cart.toDict())

    def addItem(self, customerId, productId, quantity=1):
        quantity = positiveInteger(quantity, "Quantity")
        cart = self.getCart(customerId)
        data = self.productsRepository.getById(validateId(productId))
        if not data or not data.get("isActive", True):
            raise ProductNotFoundError("Product was not found")
        cart.addItem(Product.fromDict(data), quantity)
        return self.saveCart(cart)

    def updateItemQuantity(self, customerId, productId, quantity):
        cart = self.getCart(customerId)
        data = self.productsRepository.getById(validateId(productId))
        if not data or not data.get("isActive", True):
            raise ProductNotFoundError("Product was not found")
        if not any(item.productId == productId for item in cart.items):
            raise ProductNotFoundError("Product is not in the cart")
        if int(quantity) == 0:
            cart.removeItem(productId)
        else:
            cart.updateQuantity(productId, positiveInteger(quantity, "Quantity"), data["stock"])
        return self.saveCart(cart)

    def removeItem(self, customerId, productId):
        cart = self.getCart(customerId)
        cart.removeItem(validateId(productId))
        return self.saveCart(cart)

    def clearCart(self, customerId):
        cart = self.getCart(customerId)
        cart.clear()
        return self.saveCart(cart)

    def getCartTotal(self, customerId):
        return self.getCart(customerId).total

    def validateCartForCheckout(self, customerId):
        cart = self.getCart(customerId)
        if not cart.items:
            raise EmptyCartError("The cart is empty")
        for item in cart.items:
            product = self.productsRepository.getById(item.productId)
            if not product or not product.get("isActive", True):
                raise ProductNotFoundError("A cart product is no longer available")
            if item.quantity > product.get("stock", 0):
                raise StockError("Not enough product stock")
        return cart

