from exceptions.customExceptions import CategoryNotFoundError, ProductNotFoundError, ValidationError
from utils.helpers import newId, nowUtc
from utils.validation import nonnegativeInteger, positiveNumber, requireText, validateId


class ProductService:
    def __init__(self, productsRepository, categoriesRepository):
        self.productsRepository = productsRepository
        self.categoriesRepository = categoriesRepository

    def addProduct(self, name, description, price, stock, categoryId):
        name = requireText(name, "Product name", 3, 120)
        description = requireText(description, "Description", 1, 1000)
        price = positiveNumber(price, "Price")
        stock = nonnegativeInteger(stock, "Stock")
        categoryId = validateId(categoryId)
        category = self.categoriesRepository.getById(categoryId)
        if not category or not category.get("isActive", True):
            raise CategoryNotFoundError("Active category was not found")
        now = nowUtc()
        return self.productsRepository.add({"id": newId(), "name": name, "description": description, "price": price, "stock": stock, "categoryId": categoryId, "isActive": True, "createdAt": now, "updatedAt": now})

    def getProduct(self, productId, includeInactive=False):
        product = self.productsRepository.getById(validateId(productId))
        if not product or (not includeInactive and not product.get("isActive", True)):
            raise ProductNotFoundError("Product was not found")
        return product

    def getAllProducts(self, includeInactive=False):
        values = self.productsRepository.getAll()
        return values if includeInactive else [p for p in values if p.get("isActive", True)]

    def searchProducts(self, query):
        query = str(query).casefold()
        found = []
        for product in self.getAllProducts():
            category = self.categoriesRepository.getById(product.get("categoryId")) or {}
            if query in str(product.get("id", "")).casefold() or query in product.get("name", "").casefold() or query in category.get("name", "").casefold():
                found.append(product)
        return found

    def filterProducts(self, categoryId=None, minimumPrice=None, maximumPrice=None, availableOnly=False, sortBy=None):
        values = self.getAllProducts()
        if categoryId:
            categoryId = validateId(categoryId)
            if not self.categoriesRepository.getById(categoryId):
                raise CategoryNotFoundError("Category was not found")
            values = [p for p in values if p["categoryId"] == categoryId]
        minValue = None if minimumPrice in (None, "") else positiveNumber(minimumPrice, "Minimum price")
        maxValue = None if maximumPrice in (None, "") else positiveNumber(maximumPrice, "Maximum price")
        if minValue is not None and maxValue is not None and minValue > maxValue:
            raise ValidationError("Minimum price cannot exceed maximum price")
        if minValue is not None:
            values = [p for p in values if p["price"] >= minValue]
        if maxValue is not None:
            values = [p for p in values if p["price"] <= maxValue]
        if availableOnly:
            values = [p for p in values if p["stock"] > 0]
        if sortBy in {"asc", "desc"}:
            values.sort(key=lambda p: p["price"], reverse=sortBy == "desc")
        return values

    def updateProduct(self, productId, name=None, description=None, price=None, stock=None, categoryId=None):
        product = self.getProduct(productId, True)
        if name is not None:
            product["name"] = requireText(name, "Product name", 3, 120)
        if description is not None:
            product["description"] = requireText(description, "Description", 1, 1000)
        if price is not None:
            product["price"] = positiveNumber(price, "Price")
        if stock is not None:
            product["stock"] = nonnegativeInteger(stock, "Stock")
        if categoryId is not None:
            categoryId = validateId(categoryId)
            category = self.categoriesRepository.getById(categoryId)
            if not category or not category.get("isActive", True):
                raise CategoryNotFoundError("Active category was not found")
            product["categoryId"] = categoryId
        product["updatedAt"] = nowUtc()
        return self.productsRepository.update(product["id"], product)

    def deleteProduct(self, productId):
        product = self.getProduct(productId, True)
        product["isActive"] = False
        product["updatedAt"] = nowUtc()
        return self.productsRepository.update(product["id"], product)

    def restoreProduct(self, productId):
        product = self.getProduct(productId, True)
        product["isActive"] = True
        product["updatedAt"] = nowUtc()
        return self.productsRepository.update(product["id"], product)

