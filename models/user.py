from utils.helpers import verifyPassword


class User:
    def __init__(
        self,
        id,
        name,
        surname,
        email,
        passwordHash,
        role,
        createdAt,
        isBlocked=False,
    ):
        self.id = id
        self.name = name
        self.surname = surname
        self.email = email
        self.__passwordHash = passwordHash
        self.role = role
        self.createdAt = createdAt
        self.isBlocked = isBlocked

    def getFullName(self):
        return f"{self.name} {self.surname}"

    def verifyPassword(self, password):
        return verifyPassword(password, self.__passwordHash)

    def changePassword(self, newPasswordHash):
        self.__passwordHash = newPasswordHash

    def getProfile(self):
        return {
            "id": self.id,
            "name": self.name,
            "surname": self.surname,
            "email": self.email,
            "role": self.role,
            "createdAt": self.createdAt,
            "isBlocked": self.isBlocked,
        }

    def getDashboard(self):
        return {
            "role": self.role,
            "name": self.getFullName(),
        }

    def toDict(self):
        return {
            **self.getProfile(),
            "passwordHash": self.__passwordHash,
        }