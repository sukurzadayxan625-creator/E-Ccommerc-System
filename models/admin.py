from models.user import User


class Admin(User):
    def __init__(
        self,
        id,
        name,
        surname,
        email,
        passwordHash,
        createdAt,
        isBlocked=False,
    ):
        super().__init__(
            id,
            name,
            surname,
            email,
            passwordHash,
            "admin",
            createdAt,
            isBlocked,
        )

    def getDashboard(self):
        return {
            "role": "admin",
            "message": "Admin dashboard",
        }

    def addProduct(self, productService, productData):
        return productService.add(self, productData)

    def updateProduct(self, productService, productId, productData):
        return productService.update(self, productId, productData)

    def deleteProduct(self, productService, productId):
        return productService.delete(self, productId)

    def manageOrders(self, orderService):
        return orderService.listAll(self)

    def manageUsers(self, userService):
        return userService.listCustomers(self)