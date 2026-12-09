from exceptions.customExceptions import (
    ProductNotFoundError,
    ValidationError,
)
from utils.helpers import newId, nowUtc
from utils.validation import (
    positiveNumber,
    nonnegativeInteger,
    requireText,
    validateId,
)


class ProductService:
    def __init__(self, productsRepository, categoriesRepository):
        self.productsRepository = productsRepository
        self.categoriesRepository = categoriesRepository

    def addProduct(self, name, description, price, stock, categoryId):
        name = requireText(name, "Product name", 2, 100)
        description = requireText(description, "Description", 1, 500)
        price = positiveNumber(price, "Price")
        stock = nonnegativeInteger(stock, "Stock")
        categoryId = validateId(categoryId)

        self.categoriesRepository.getById(categoryId)

        product = {
            "id": newId(),
            "name": name,
            "description": description,
            "price": price,
            "stock": stock,
            "categoryId": categoryId,
            "isActive": True,
            "createdAt": nowUtc(),
            "updatedAt": nowUtc(),
        }
        return self.productsRepository.add(product)

    def getProduct(self, productId):
        productId = validateId(productId)
        product = self.productsRepository.getById(productId)

        if not product.get("isActive", True):
            raise ProductNotFoundError("Product was not found")

        return product

    def getAllProducts(self, includeInactive=False):
        products = self.productsRepository.getAll()

        if includeInactive:
            return products

        return [product for product in products if product.get("isActive", True)]

    def searchProducts(self, searchText):
        searchText = requireText(searchText, "Search text", 1, 100).casefold()
        products = self.getAllProducts()

        return [
            product
            for product in products
            if searchText in product.get("name", "").casefold()
            or searchText in product.get("description", "").casefold()
        ]

    def filterProducts(self, categoryId=None, minimumPrice=None, maximumPrice=None):
        products = self.getAllProducts()

        if categoryId is not None:
            categoryId = validateId(categoryId)
            self.categoriesRepository.getById(categoryId)

        if minimumPrice is not None:
            minimumPrice = positiveNumber(minimumPrice, "Minimum price")

        if maximumPrice is not None:
            maximumPrice = positiveNumber(maximumPrice, "Maximum price")

        if minimumPrice is not None and maximumPrice is not None:
            if minimumPrice > maximumPrice:
                raise ValidationError("Minimum price cannot exceed maximum price")

        result = []

        for product in products:
            if categoryId is not None and product.get("categoryId") != categoryId:
                continue
            if minimumPrice is not None and product.get("price", 0) < minimumPrice:
                continue
            if maximumPrice is not None and product.get("price", 0) > maximumPrice:
                continue
            result.append(product)

        return result

    def updateProduct(
        self,
        productId,
        name=None,
        description=None,
        price=None,
        stock=None,
        categoryId=None,
    ):
        productId = validateId(productId)
        product = self.productsRepository.getById(productId)

        if name is not None:
            product["name"] = requireText(name, "Product name", 2, 100)
        if description is not None:
            product["description"] = requireText(description, "Description", 1, 500)
        if price is not None:
            product["price"] = positiveNumber(price, "Price")
        if stock is not None:
            product["stock"] = nonnegativeInteger(stock, "Stock")
        if categoryId is not None:
            categoryId = validateId(categoryId)
            self.categoriesRepository.getById(categoryId)
            product["categoryId"] = categoryId

        product["updatedAt"] = nowUtc()
        return self.productsRepository.update(productId, product)

    def deleteProduct(self, productId):
        productId = validateId(productId)
        product = self.productsRepository.getById(productId)
        product["isActive"] = False
        product["updatedAt"] = nowUtc()
        return self.productsRepository.update(productId, product)

    def restoreProduct(self, productId):
        productId = validateId(productId)
        product = self.productsRepository.getById(productId)
        product["isActive"] = True
        product["updatedAt"] = nowUtc()
        return self.productsRepository.update(productId, product)