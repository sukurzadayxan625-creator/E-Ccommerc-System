import secrets
import string

from exceptions.customExceptions import (
    AuthenticationError,
    DuplicateEmailError,
)
from models.admin import Admin
from models.cart import Cart
from models.customer import Customer
from utils.helpers import hashPassword, newId, nowUtc
from utils.validation import (
    validateConfirmPassword,
    validateEmail,
    validateName,
    validatePassword,
)


class AuthService:
    def __init__(self, usersRepository, cartsRepository):
        self.usersRepository = usersRepository
        self.cartsRepository = cartsRepository

    def ensureDefaultAdmin(self):
        users = self.usersRepository.getAll()

        if any(user.get("role") == "admin" for user in users):
            return None

        alphabet = string.ascii_letters + string.digits
        temporaryPassword = "".join(
            secrets.choice(alphabet) for item in range(16)
        )

        admin = Admin(
            newId(),
            "Store",
            "Admin",
            "admin@example.com",
            hashPassword(temporaryPassword),
            nowUtc(),
        )

        self.usersRepository.add(admin.toDict())

        return {
            "email": admin.email,
            "password": temporaryPassword,
        }

    def register(
        self,
        name,
        surname,
        email,
        password,
        confirmPassword,
    ):
        name = validateName(name)
        surname = validateName(surname)
        email = validateEmail(email)
        password = validatePassword(password)
        validateConfirmPassword(password, confirmPassword)

        users = self.usersRepository.getAll()
        if any(user["email"].lower() == email for user in users):
            raise DuplicateEmailError(
                "An account with this email already exists."
            )

        customer = Customer(
            newId(),
            name,
            surname,
            email,
            hashPassword(password),
            nowUtc(),
        )

        userData = customer.toDict()
        userData.pop("cart", None)

        self.usersRepository.add(userData)
        self.cartsRepository.add(customer.cart.toDict())

        return customer

    def login(self, email, password):
        email = validateEmail(email)
        users = self.usersRepository.getAll()

        userData = next(
            (
                user
                for user in users
                if user["email"].lower() == email
            ),
            None,
        )

        if not userData:
            raise AuthenticationError(
                "Email or password is incorrect."
            )

        if userData.get("isBlocked", False):
            raise AuthenticationError("This account is blocked.")

        if userData["role"] == "admin":
            user = Admin(
                userData["id"],
                userData["name"],
                userData["surname"],
                userData["email"],
                userData["passwordHash"],
                userData["createdAt"],
                userData.get("isBlocked", False),
            )
        else:
            cartData = next(
                (
                    cart
                    for cart in self.cartsRepository.getAll()
                    if cart["customerId"] == userData["id"]
                ),
                None,
            )

            cart = (
                Cart.fromDict(cartData)
                if cartData
                else Cart(userData["id"])
            )

            user = Customer(
                userData["id"],
                userData["name"],
                userData["surname"],
                userData["email"],
                userData["passwordHash"],
                userData["createdAt"],
                userData.get("isBlocked", False),
                cart,
            )

        if not user.verifyPassword(password):
            raise AuthenticationError(
                "Email or password is incorrect."
            )

        return user