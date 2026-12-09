from pathlib import Path

from exceptions.customExceptions import StoreError
from repostories.jsonRepo import JsonRepo
from services.authService import AuthService
from services.cartService import CartService
from services.categoryService import CategoryService
from services.orderService import OrderService
from services.productService import ProductService
from services.userService import UserService
from utils.helpers import newId, nowUtc, money


basePath = Path(__file__).resolve().parent
dataPath = basePath / "dataBase"
usersRepository = JsonRepo(dataPath / "users.json")
productsRepository = JsonRepo(dataPath / "products.json")
categoriesRepository = JsonRepo(dataPath / "categories.json")
ordersRepository = JsonRepo(dataPath / "orders.json")
cartsRepository = JsonRepo(dataPath / "carts.json", "customerId")

auth = AuthService(usersRepository, cartsRepository)
products = ProductService(productsRepository, categoriesRepository)
categories = CategoryService(categoriesRepository, productsRepository)
carts = CartService(cartsRepository, productsRepository)
orders = OrderService(ordersRepository, productsRepository, cartsRepository, carts)
users = UserService(usersRepository)


def seedData():
    categoryNames = ["Electronics", "Home", "Books", "Clothing", "Sports"]
    if not categoriesRepository.getAll():
        for name in categoryNames:
            categories.addCategory(name, name + " products")
    if not productsRepository.getAll():
        allCategories = categories.getAllCategories()
        sampleProducts = [
            ("Laptop", "Portable computer", 1500, 8, 0),
            ("Phone", "Smartphone", 800, 12, 0),
            ("Headphones", "Over-ear headphones", 90, 20, 0),
            ("Keyboard", "Mechanical keyboard", 75, 15, 0),
            ("Monitor", "Full HD display", 220, 10, 0),
            ("Desk Lamp", "LED desk lamp", 35, 18, 1),
            ("Coffee Maker", "Home coffee maker", 120, 7, 1),
            ("Water Bottle", "Reusable bottle", 18, 30, 1),
            ("Python Basics", "Programming book", 25, 22, 2),
            ("World History", "History book", 30, 14, 2),
            ("T-Shirt", "Cotton shirt", 20, 40, 3),
            ("Jacket", "Light jacket", 85, 11, 3),
            ("Running Shoes", "Sports shoes", 95, 16, 4),
            ("Yoga Mat", "Exercise mat", 28, 25, 4),
            ("Football", "Size 5 football", 32, 19, 4),
        ]
        for name, description, price, stock, categoryIndex in sampleProducts:
            products.addProduct(name, description, price, stock, allCategories[categoryIndex]["id"])
    credentials = auth.ensureDefaultAdmin()
    if credentials:
        print("Default admin account created")
        print("Email: " + credentials["email"])
        print("Password: " + credentials["password"])
        print("Save this password before continuing.")


def ask(label):
    try:
        return input(label).strip()
    except EOFError:
        return "0"


def showProducts(items):
    if not items:
        print("No products found.")
        return
    for item in items:
        category = categoriesRepository.getById(item["categoryId"]) or {}
        stockText = str(item["stock"]) if item["stock"] else "Out of Stock"
        print(f'{item["id"]} | {item["name"]} | {money(item["price"])} | Stock: {stockText} | Category: {category.get("name", "Unknown")} | {"Active" if item.get("isActive", True) else "Inactive"}')


def showOrders(items):
    if not items:
        print("No orders found.")
        return
    for order in items:
        print(f'{order["id"]} | Customer: {order["customerId"]} | Total: {money(order["totalPrice"])} | {order["status"]} | {order["orderDate"]}')


def productMenu():
    while True:
        print("\nProducts: 1 Add  2 Show  3 Update  4 Deactivate  5 Search  0 Back")
        choice = ask("> ")
        if choice == "0":
            return
        if choice == "1":
            showCategories()
            products.addProduct(ask("Name: "), ask("Description: "), ask("Price: "), ask("Stock: "), ask("Category ID: "))
            print("Product added.")
        elif choice == "2":
            showProducts(products.getAllProducts(True))
        elif choice == "3":
            productId = ask("Product ID: ")
            print("Leave a field empty to keep its current value.")
            products.updateProduct(productId, ask("Name: ") or None, ask("Description: ") or None, ask("Price: ") or None, ask("Stock: ") or None, ask("Category ID: ") or None)
            print("Product updated.")
        elif choice == "4":
            productId = ask("Product ID: ")
            if ask("Deactivate this product? (y/n): ").lower() == "y":
                products.deleteProduct(productId)
                print("Product deactivated.")
        elif choice == "5":
            showProducts(products.searchProducts(ask("Search by ID, name, or category: ")))
        else:
            print("Invalid choice.")


def showCategories():
    for item in categories.getAllCategories(True):
        print(f'{item["id"]} | {item["name"]} | {"Active" if item.get("isActive", True) else "Inactive"}')


def categoryMenu():
    while True:
        print("\nCategories: 1 Add  2 Show  3 Update  4 Deactivate  5 Search  0 Back")
        choice = ask("> ")
        if choice == "0":
            return
        if choice == "1":
            categories.addCategory(ask("Name: "), ask("Description: "))
            print("Category added.")
        elif choice == "2":
            showCategories()
        elif choice == "3":
            categoryId = ask("Category ID: ")
            categories.updateCategory(categoryId, ask("New name (empty to keep): ") or None, ask("New description (empty to keep): ") or None)
            print("Category updated.")
        elif choice == "4":
            categories.deleteCategory(ask("Category ID: "))
            print("Category deactivated.")
        elif choice == "5":
            for item in categories.searchCategories(ask("Search: ")):
                print(item["id"], item["name"], item.get("description", ""))
        else:
            print("Invalid choice.")


def orderMenu():
    while True:
        print("\nOrders: 1 Show all  2 Find ID  3 Filter status  4 Update status  0 Back")
        choice = ask("> ")
        if choice == "0":
            return
        if choice == "1":
            showOrders(orders.getAllOrders())
        elif choice == "2":
            item = orders.getOrder(ask("Order ID: "))
            showOrders([item])
            for line in item["items"]:
                print(line["productName"], line["quantity"], money(line["unitPrice"]), money(line["subtotal"]))
        elif choice == "3":
            showOrders(orders.filterOrdersByStatus(ask("Status: ")))
        elif choice == "4":
            orderId = ask("Order ID: ")
            status = ask("New status (Confirmed/Processing/Shipped/Delivered/Cancelled): ")
            orders.updateOrderStatus(orderId, status)
            print("Order status updated.")
        else:
            print("Invalid choice.")


def customerManagement():
    while True:
        print("\nCustomers: 1 Show  2 Find ID  3 Find email  4 View orders  5 Block  6 Unblock  0 Back")
        choice = ask("> ")
        if choice == "0":
            return
        customers = [u for u in users.getAllUsers() if u.get("role") == "customer"]
        if choice == "1":
            for user in customers:
                print(user["id"], user["name"], user["surname"], user["email"], "Blocked" if user.get("isBlocked") else "Active")
        elif choice == "2":
            user = users.getUser(ask("Customer ID: "))
            if user.get("role") != "customer":
                print("Customer was not found.")
            else:
                print(user)
        elif choice == "3":
            email = ask("Email: ").lower()
            for user in customers:
                if user["email"].lower() == email:
                    print(user["id"], user["name"], user["surname"], user["email"])
        elif choice == "4":
            showOrders(orders.getCustomerOrders(ask("Customer ID: ")))
        elif choice in {"5", "6"}:
            userId = ask("Customer ID: ")
            (users.blockUser if choice == "5" else users.unblockUser)(userId)
            print("Customer updated.")
        else:
            print("Invalid choice.")


def adminMenu(admin):
    while True:
        print("\nADMIN PANEL")
        print("1 Products  2 Categories  3 Orders  4 Customers  5 Statistics  0 Logout")
        choice = ask("> ")
        if choice == "0":
            return
        if choice == "1":
            productMenu()
        elif choice == "2":
            categoryMenu()
        elif choice == "3":
            orderMenu()
        elif choice == "4":
            customerManagement()
        elif choice == "5":
            allOrders = orders.getAllOrders()
            print("Total products:", len(products.getAllProducts(True)))
            print("Active products:", len(products.getAllProducts()))
            print("Total customers:", sum(u.get("role") == "customer" for u in users.getAllUsers()))
            print("Total orders:", len(allOrders))
            for status in ("Pending", "Delivered", "Cancelled"):
                print(status + " orders:", sum(o.get("status") == status for o in allOrders))
            print("Revenue:", money(sum(o["totalPrice"] for o in allOrders if o.get("status") == "Delivered")))
        else:
            print("Invalid choice.")


def viewCart(customer):
    cart = carts.getCart(customer.id)
    if not cart.items:
        print("Your cart is empty.")
        return
    for item in cart.items:
        print(f"{item.productName} | {money(item.unitPrice)} x {item.quantity} = {money(item.subtotal)}")
    print("Total:", money(cart.total))


def customerMenu(customer):
    while True:
        print("\nCUSTOMER PANEL")
        print("1 Browse  2 Search  3 Filter  4 Details  5 Cart  6 Orders  7 Profile  8 Change password  0 Logout")
        choice = ask("> ")
        if choice == "0":
            return
        if choice == "1":
            showProducts(products.getAllProducts())
        elif choice == "2":
            showProducts(products.searchProducts(ask("Search: ")))
        elif choice == "3":
            showCategories()
            categoryId = ask("Category ID (empty for any): ") or None
            minimum = ask("Minimum price (empty for any): ") or None
            maximum = ask("Maximum price (empty for any): ") or None
            available = ask("Only in-stock products? (y/n): ").lower() == "y"
            sort = ask("Sort price (asc/desc/empty): ").lower() or None
            showProducts(products.filterProducts(categoryId, minimum, maximum, available, sort))
        elif choice == "4":
            item = products.getProduct(ask("Product ID: "))
            showProducts([item])
            print(item["description"])
        elif choice == "5":
            while True:
                viewCart(customer)
                print("Cart: 1 Add  2 Change quantity  3 Remove  4 Clear  5 Checkout  0 Back")
                action = ask("> ")
                if action == "0":
                    break
                if action == "1":
                    carts.addItem(customer.id, ask("Product ID: "), ask("Quantity: "))
                elif action == "2":
                    carts.updateItemQuantity(customer.id, ask("Product ID: "), int(ask("New quantity (0 removes): ")))
                elif action == "3":
                    productId = ask("Product ID: ")
                    if ask("Remove this item? (y/n): ").lower() == "y":
                        carts.removeItem(customer.id, productId)
                elif action == "4":
                    if ask("Clear the cart? (y/n): ").lower() == "y":
                        carts.clearCart(customer.id)
                elif action == "5":
                    preview = carts.validateCartForCheckout(customer.id)
                    print("Order total:", money(preview.total))
                    if ask("Confirm checkout? (y/n): ").lower() == "y":
                        result = orders.checkout(customer.id, ask("Shipping address: "))
                        print("Order created:", result["id"])
                else:
                    print("Invalid choice.")
        elif choice == "6":
            while True:
                mine = orders.getCustomerOrders(customer.id)
                showOrders(mine)
                print("Orders: 1 Details  2 Search ID  3 Filter status  4 Cancel  0 Back")
                action = ask("> ")
                if action == "0":
                    break
                if action == "1":
                    item = orders.getOrder(ask("Order ID: "))
                    if item["customerId"] != customer.id:
                        raise StoreError("Order was not found.")
                    for line in item["items"]:
                        print(line)
                elif action == "2":
                    item = orders.getOrder(ask("Order ID: "))
                    if item["customerId"] != customer.id:
                        raise StoreError("Order was not found.")
                    showOrders([item])
                elif action == "3":
                    status = ask("Status: ").casefold()
                    showOrders([o for o in mine if o["status"].casefold() == status])
                elif action == "4":
                    orders.cancelOrder(ask("Order ID: "), customer.id)
                    print("Order cancelled.")
        elif choice == "7":
            print(customer.getProfile())
            customer.name = ask("New name (empty to keep): ") or customer.name
            customer.surname = ask("New surname (empty to keep): ") or customer.surname
            users.updateProfile(customer.id, customer.name, customer.surname)
            print("Profile updated.")
        elif choice == "8":
            newPassword = ask("New password: ")
            confirm = ask("Confirm password: ")
            auth.changePassword(customer.id, newPassword, confirm)
            print("Password changed.")
        else:
            print("Invalid choice.")


def run():
    seedData()
    while True:
        print("\nE-COMMERCE SYSTEM\n1 Register  2 Login  0 Exit")
        choice = ask("> ")
        try:
            if choice == "0":
                return
            if choice == "1":
                user = auth.register(ask("Name: "), ask("Surname: "), ask("Email: "), ask("Password: "), ask("Confirm password: "))
                print("Account created. You can now log in.")
            elif choice == "2":
                user = auth.login(ask("Email: "), ask("Password: "))
                if user.role == "admin":
                    adminMenu(user)
                else:
                    customerMenu(user)
            else:
                print("Invalid choice.")
        except (StoreError, ValueError, KeyError) as error:
            print("Error:", error)


if __name__ == "__main__":
    run()



