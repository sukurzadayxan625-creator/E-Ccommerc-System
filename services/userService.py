from exceptions.customExceptions import (
    AuthenticationError,
    UserNotFoundError,
)
from utils.helpers import nowUtc
from utils.validation import requireText, validateId


class UserService:
    def __init__(self, usersRepository):
        self.usersRepository = usersRepository

    def getUser(self, userId):
        userId = validateId(userId)
        return self.usersRepository.getById(userId)

    def getAllUsers(self, includeBlocked=True):
        users = self.usersRepository.getAll()

        if includeBlocked:
            return users

        return [user for user in users if not user.get("isBlocked", False)]

    def updateProfile(self, userId, name=None, email=None):
        userId = validateId(userId)
        user = self.usersRepository.getById(userId)

        if name is not None:
            user["name"] = requireText(name, "Name", 2, 80)

        if email is not None:
            email = requireText(email, "Email", 5, 120).lower()

            for existingUser in self.usersRepository.getAll():
                if (
                    existingUser.get("id") != userId
                    and existingUser.get("email", "").lower() == email
                ):
                    raise AuthenticationError("This email is already in use")

            user["email"] = email

        user["updatedAt"] = nowUtc()
        return self.usersRepository.update(userId, user)

    def setBlocked(self, userId, isBlocked):
        userId = validateId(userId)
        user = self.usersRepository.getById(userId)

        if user.get("role") == "admin":
            raise AuthenticationError("An admin account cannot be blocked")

        user["isBlocked"] = bool(isBlocked)
        user["updatedAt"] = nowUtc()
        return self.usersRepository.update(userId, user)

    def blockUser(self, userId):
        return self.setBlocked(userId, True)

    def unblockUser(self, userId):
        return self.setBlocked(userId, False)

    def deleteUser(self, userId):
        userId = validateId(userId)
        user = self.usersRepository.getById(userId)

        if user.get("role") == "admin":
            raise AuthenticationError("An admin account cannot be deleted")

        return self.usersRepository.delete(userId)