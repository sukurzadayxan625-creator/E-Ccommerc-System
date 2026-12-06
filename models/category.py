from utils.helpers import nowUtc
from utils.validation import requireText


class Category:
    def __init__(
        self,
        id,
        name,
        description="",
        isActive=True,
        createdAt=None,
        updatedAt=None,
    ):
        self.id = id
        self.name = requireText(name, "Category name")
        self.description = description.strip()
        self.isActive = isActive
        self.createdAt = createdAt or nowUtc()
        self.updatedAt = updatedAt or self.createdAt

    def update(self, name, description):
        self.name = requireText(name, "Category name")
        self.description = description.strip()
        self.updatedAt = nowUtc()

    def deactivate(self):
        self.isActive = False
        self.updatedAt = nowUtc()

    def activate(self):
        self.isActive = True
        self.updatedAt = nowUtc()

    def toDict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "isActive": self.isActive,
            "createdAt": self.createdAt,
            "updatedAt": self.updatedAt,
        }

    @classmethod
    def fromDict(cls, data):
        return cls(
            data["id"],
            data["name"],
            data.get("description", ""),
            data.get("isActive", True),
            data.get("createdAt"),
            data.get("updatedAt"),
        )