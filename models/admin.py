from models.user import User


class Admin(User):
    def __init__(self, id, name, surname, email, passwordHash, createdAt, isBlocked=False):
        super().__init__(id, name, surname, email, passwordHash, "admin", createdAt, isBlocked)

    def getDashboard(self):
        return {"role": "admin", "message": "Admin dashboard"}

    def addProduct(self, productService, **productData):
        return productService.addProduct(**productData)

    def updateProduct(self, productService, productId, **productData):
        return productService.updateProduct(productId, **productData)

    def deleteProduct(self, productService, productId):
        return productService.deleteProduct(productId)

    def manageOrders(self, orderService):
        return orderService.getAllOrders()

    def manageUsers(self, userService):
        return userService.getCustomers()

