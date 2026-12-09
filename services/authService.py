import secrets
import string

from exceptions.customExceptions import AuthenticationError, DuplicateEmailError
from models.admin import Admin
from models.cart import Cart
from models.customer import Customer
from utils.helpers import hashPassword, newId, nowUtc, verifyPassword
from utils.validation import validateConfirmPassword, validateEmail, validateName, validatePassword, validateId


class AuthService:
    def __init__(self, usersRepository, cartsRepository):
        self.usersRepository = usersRepository
        self.cartsRepository = cartsRepository

    def ensureDefaultAdmin(self):
        if any(user.get("role") == "admin" for user in self.usersRepository.getAll()):
            return None
        alphabet = string.ascii_letters + string.digits
        password = "Adm" + "".join(secrets.choice(alphabet) for _ in range(15)) + "1"
        admin = Admin(newId(), "Store", "Admin", "admin@example.com", hashPassword(password), nowUtc())
        self.usersRepository.add(admin.toDict())
        return {"email": admin.email, "password": password}

    def register(self, name, surname, email, password, confirmPassword):
        name = validateName(name)
        surname = validateName(surname)
        email = validateEmail(email)
        password = validatePassword(password)
        validateConfirmPassword(password, confirmPassword)
        if any(user.get("email", "").casefold() == email for user in self.usersRepository.getAll()):
            raise DuplicateEmailError("An account with this email already exists")
        customer = Customer(newId(), name, surname, email, hashPassword(password), nowUtc())
        userData = customer.toDict()
        userData.pop("cart", None)
        self.usersRepository.add(userData)
        self.cartsRepository.add(customer.cart.toDict())
        return customer

    def login(self, email, password):
        email = validateEmail(email)
        data = next((u for u in self.usersRepository.getAll() if u.get("email", "").casefold() == email), None)
        if not data or data.get("isBlocked", False) or not verifyPassword(password, data.get("passwordHash", "")):
            raise AuthenticationError("Email or password is incorrect, or the account is blocked")
        if data.get("role") == "admin":
            return Admin(data["id"], data["name"], data["surname"], data["email"], data["passwordHash"], data["createdAt"], data.get("isBlocked", False))
        cartData = self.cartsRepository.getById(data["id"])
        cart = Cart.fromDict(cartData) if cartData else Cart(data["id"])
        return Customer(data["id"], data["name"], data["surname"], data["email"], data["passwordHash"], data["createdAt"], data.get("isBlocked", False), cart)

    def changePassword(self, userId, newPassword, confirmPassword):
        userId = validateId(userId)
        data = self.usersRepository.getById(userId)
        if not data:
            raise AuthenticationError("User was not found")
        newPassword = validatePassword(newPassword)
        validateConfirmPassword(newPassword, confirmPassword)
        data["passwordHash"] = hashPassword(newPassword)
        data["updatedAt"] = nowUtc()
        return self.usersRepository.update(userId, data)

