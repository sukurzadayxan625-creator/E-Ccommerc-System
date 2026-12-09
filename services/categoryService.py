from exceptions.customExceptions import CategoryNotFoundError, ValidationError
from utils.helpers import newId, nowUtc
from utils.validation import requireText, validateId


class CategoryService:
    def __init__(self, categoriesRepository, productsRepository=None):
        self.categoriesRepository = categoriesRepository
        self.productsRepository = productsRepository

    def addCategory(self, name, description=""):
        name = requireText(name, "Category name", 2, 60)
        description = str(description or "").strip()
        if any(c.get("name", "").casefold() == name.casefold() for c in self.categoriesRepository.getAll()):
            raise ValidationError("A category with this name already exists")
        now = nowUtc()
        return self.categoriesRepository.add({"id": newId(), "name": name, "description": description, "isActive": True, "createdAt": now, "updatedAt": now})

    def getCategory(self, categoryId):
        category = self.categoriesRepository.getById(validateId(categoryId))
        if not category:
            raise CategoryNotFoundError("Category was not found")
        return category

    def getAllCategories(self, includeInactive=False):
        values = self.categoriesRepository.getAll()
        return values if includeInactive else [c for c in values if c.get("isActive", True)]

    def searchCategories(self, query):
        query = str(query).casefold()
        return [c for c in self.getAllCategories() if query in c.get("name", "").casefold() or query in c.get("description", "").casefold()]

    def updateCategory(self, categoryId, name=None, description=None):
        category = self.getCategory(categoryId)
        if name is not None:
            name = requireText(name, "Category name", 2, 60)
            if any(c["id"] != category["id"] and c["name"].casefold() == name.casefold() for c in self.categoriesRepository.getAll()):
                raise ValidationError("A category with this name already exists")
            category["name"] = name
        if description is not None:
            category["description"] = str(description).strip()
        category["updatedAt"] = nowUtc()
        return self.categoriesRepository.update(category["id"], category)

    def deleteCategory(self, categoryId):
        category = self.getCategory(categoryId)
        if self.productsRepository and any(p.get("categoryId") == category["id"] and p.get("isActive", True) for p in self.productsRepository.getAll()):
            raise ValidationError("This category still has active products")
        category["isActive"] = False
        category["updatedAt"] = nowUtc()
        return self.categoriesRepository.update(category["id"], category)

