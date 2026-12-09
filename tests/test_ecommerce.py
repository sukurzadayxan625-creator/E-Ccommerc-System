import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from exceptions.customExceptions import DuplicateEmailError, InvalidOrderStatusError, StockError, ValidationError
from repostories.jsonRepo import JsonRepo
from services.authService import AuthService
from services.cartService import CartService
from services.categoryService import CategoryService
from services.orderService import OrderService
from services.productService import ProductService


class EcommerceSystemTests(unittest.TestCase):
    def setUp(self):
        self.temporaryDirectory = tempfile.TemporaryDirectory()
        root = Path(self.temporaryDirectory.name)
        self.usersRepository = JsonRepo(root / "users.json")
        self.cartsRepository = JsonRepo(root / "carts.json", "customerId")
        self.productsRepository = JsonRepo(root / "products.json")
        self.categoriesRepository = JsonRepo(root / "categories.json")
        self.ordersRepository = JsonRepo(root / "orders.json")
        self.auth = AuthService(self.usersRepository, self.cartsRepository)
        self.categoryService = CategoryService(self.categoriesRepository, self.productsRepository)
        self.productService = ProductService(self.productsRepository, self.categoriesRepository)
        self.cartService = CartService(self.cartsRepository, self.productsRepository)
        self.orderService = OrderService(self.ordersRepository, self.productsRepository, self.cartsRepository, self.cartService)
        self.category = self.categoryService.addCategory("Test category")
        self.product = self.productService.addProduct("Test product", "Test description", 12.5, 4, self.category["id"])
        self.customer = self.auth.register("Test", "Customer", "test@example.com", "Abcdefg1", "Abcdefg1")

    def tearDown(self):
        self.temporaryDirectory.cleanup()

    def testRegistrationLoginAndDuplicateEmail(self):
        user = self.auth.login("TEST@example.com", "Abcdefg1")
        self.assertEqual(user.id, self.customer.id)
        with self.assertRaises(DuplicateEmailError):
            self.auth.register("Another", "Customer", "test@example.com", "Abcdefg1", "Abcdefg1")
        storedUser = self.usersRepository.getById(self.customer.id)
        self.assertNotIn("password", storedUser)
        self.assertNotEqual(storedUser["passwordHash"], "Abcdefg1")

    def testProductValidationAndSearch(self):
        self.assertEqual(self.productService.searchProducts("TEST PRODUCT")[0]["id"], self.product["id"])
        with self.assertRaises(ValidationError):
            self.productService.addProduct("Bad", "Description", 0, 1, self.category["id"])

    def testCartCombinesItemsAndChecksStock(self):
        self.cartService.addItem(self.customer.id, self.product["id"], 2)
        self.cartService.addItem(self.customer.id, self.product["id"], 1)
        cart = self.cartService.getCart(self.customer.id)
        self.assertEqual(len(cart.items), 1)
        self.assertEqual(cart.items[0].quantity, 3)
        with self.assertRaises(StockError):
            self.cartService.addItem(self.customer.id, self.product["id"], 2)

    def testCheckoutSnapshotsPriceAndCancellationRestoresStock(self):
        self.cartService.addItem(self.customer.id, self.product["id"], 2)
        order = self.orderService.checkout(self.customer.id, "10 Main Street, Baku")
        self.assertEqual(order["totalPrice"], 25.0)
        self.assertEqual(order["items"][0]["productName"], "Test product")
        self.assertEqual(self.productsRepository.getById(self.product["id"])["stock"], 2)
        self.orderService.cancelOrder(order["id"], self.customer.id)
        self.assertEqual(self.productsRepository.getById(self.product["id"])["stock"], 4)
        with self.assertRaises(InvalidOrderStatusError):
            self.orderService.cancelOrder(order["id"], self.customer.id)

    def testCheckoutFailureDoesNotChangeStock(self):
        self.cartService.addItem(self.customer.id, self.product["id"], 3)
        changedProduct = self.productsRepository.getById(self.product["id"])
        changedProduct["stock"] = 2
        self.productsRepository.update(changedProduct["id"], changedProduct)
        with self.assertRaises(StockError):
            self.orderService.checkout(self.customer.id, "10 Main Street, Baku")
        self.assertEqual(self.productsRepository.getById(self.product["id"])["stock"], 2)
        self.assertEqual(self.ordersRepository.getAll(), [])

    def testJsonRepositoryPersistsRecords(self):
        saved = self.productsRepository.getById(self.product["id"])
        self.assertEqual(saved["name"], "Test product")
        self.assertEqual(len(self.productsRepository.getAll()), 1)


if __name__ == "__main__":
    unittest.main()




