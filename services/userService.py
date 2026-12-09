from exceptions.customExceptions import AuthenticationError, DuplicateEmailError, UserNotFoundError
from utils.helpers import nowUtc
from utils.validation import requireText, validateEmail, validateId


class UserService:
    def __init__(self, usersRepository):
        self.usersRepository = usersRepository

    def getUser(self, userId):
        user = self.usersRepository.getById(validateId(userId))
        if not user:
            raise UserNotFoundError("User was not found")
        return user

    def getAllUsers(self, includeBlocked=True):
        values = self.usersRepository.getAll()
        return values if includeBlocked else [u for u in values if not u.get("isBlocked", False)]

    def getCustomers(self, includeBlocked=True):
        return [u for u in self.getAllUsers(includeBlocked) if u.get("role") == "customer"]

    def updateProfile(self, userId, name=None, surname=None, email=None):
        user = self.getUser(userId)
        if name is not None:
            user["name"] = requireText(name, "Name", 1, 80)
        if surname is not None:
            user["surname"] = requireText(surname, "Surname", 1, 80)
        if email is not None:
            email = validateEmail(email)
            for existing in self.usersRepository.getAll():
                if existing["id"] != user["id"] and existing.get("email", "").casefold() == email:
                    raise DuplicateEmailError("This email is already in use")
            user["email"] = email
        user["updatedAt"] = nowUtc()
        return self.usersRepository.update(user["id"], user)

    def setBlocked(self, userId, blocked):
        user = self.getUser(userId)
        if user.get("role") != "customer":
            raise AuthenticationError("Only customer accounts can be blocked")
        user["isBlocked"] = bool(blocked)
        user["updatedAt"] = nowUtc()
        return self.usersRepository.update(user["id"], user)

    def blockUser(self, userId):
        return self.setBlocked(userId, True)

    def unblockUser(self, userId):
        return self.setBlocked(userId, False)

    def deleteUser(self, userId):
        user = self.getUser(userId)
        if user.get("role") == "admin":
            raise AuthenticationError("An admin account cannot be deleted")
        return self.usersRepository.delete(user["id"])

