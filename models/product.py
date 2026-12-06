from utils.helpers import nowUtc
from utils.validation import nonnegativeInteger, positiveNumber, requireText


class Product:
    def __init__(
        self,
        id,
        name,
        description,
        price,
        stock,
        categoryId,
        createdAt=None,
        updatedAt=None,
        isActive=True,
    ):
        self.id = id
        self.name = requireText(name, "Product name", 3)
        self.description = requireText(description, "Description")
        self.categoryId = categoryId
        self.createdAt = createdAt or nowUtc()
        self.updatedAt = updatedAt or self.createdAt
        self.isActive = isActive
        self.__price = 0
        self.__stock = 0
        self.setPrice(price)
        self.setStock(stock)

    @property
    def price(self):
        return self.__price

    @property
    def stock(self):
        return self.__stock

    def setPrice(self, price):
        self.__price = positiveNumber(price, "Price")
        self.updatedAt = nowUtc()

    def setStock(self, stock):
        self.__stock = nonnegativeInteger(stock, "Stock")
        self.updatedAt = nowUtc()

    def deactivate(self):
        self.isActive = False
        self.updatedAt = nowUtc()

    def activate(self):
        self.isActive = True
        self.updatedAt = nowUtc()

    def getProductDetails(self):
        return self.toDict()

    def toDict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "price": self.__price,
            "stock": self.__stock,
            "categoryId": self.categoryId,
            "createdAt": self.createdAt,
            "updatedAt": self.updatedAt,
            "isActive": self.isActive,
        }

    @classmethod
    def fromDict(cls, data):
        return cls(
            data["id"],
            data["name"],
            data["description"],
            data["price"],
            data["stock"],
            data["categoryId"],
            data.get("createdAt"),
            data.get("updatedAt"),
            data.get("isActive", True),
        )