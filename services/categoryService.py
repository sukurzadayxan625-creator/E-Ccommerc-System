from utils.helpers import newId, nowUtc
from utils.validation import requireText, validateId


class CategoryService:
    def __init__(self, categoriesRepository):
        self.categoriesRepository = categoriesRepository

    def addCategory(self, name, description=""):
        name = requireText(name, "Category name", 2, 60)

        if description:
            description = requireText(description, "Description", 1, 300)

        for category in self.categoriesRepository.getAll():
            if category.get("name", "").casefold() == name.casefold():
                raise ValueError("A category with this name already exists")

        category = {
            "id": newId(),
            "name": name,
            "description": description,
            "isActive": True,
            "createdAt": nowUtc(),
            "updatedAt": nowUtc(),
        }
        return self.categoriesRepository.add(category)

    def getCategory(self, categoryId):
        categoryId = validateId(categoryId)
        return self.categoriesRepository.getById(categoryId)

    def getAllCategories(self, includeInactive=False):
        categories = self.categoriesRepository.getAll()

        if includeInactive:
            return categories

        return [
            category
            for category in categories
            if category.get("isActive", True)
        ]

    def updateCategory(self, categoryId, name=None, description=None):
        categoryId = validateId(categoryId)
        category = self.categoriesRepository.getById(categoryId)

        if name is not None:
            name = requireText(name, "Category name", 2, 60)

            for existingCategory in self.categoriesRepository.getAll():
                if (
                    existingCategory.get("id") != categoryId
                    and existingCategory.get("name", "").casefold() == name.casefold()
                ):
                    raise ValueError("A category with this name already exists")

            category["name"] = name

        if description is not None:
            if description:
                description = requireText(description, "Description", 1, 300)
            category["description"] = description

        category["updatedAt"] = nowUtc()
        return self.categoriesRepository.update(categoryId, category)

    def deleteCategory(self, categoryId):
        categoryId = validateId(categoryId)
        category = self.categoriesRepository.getById(categoryId)
        category["isActive"] = False
        category["updatedAt"] = nowUtc()
        return self.categoriesRepository.update(categoryId, category)