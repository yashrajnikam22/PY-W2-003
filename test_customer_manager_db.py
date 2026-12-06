
from app.customers.customer import Customer
from app.customers.customer_manager import CustomerManager
from database.repositories.customer_repository import CustomerRepository


repository = CustomerRepository()

manager = CustomerManager(
    customer_repository=repository
)

# 1. Add customer
customer = Customer(
    "CUST002",
    "Amit Patil",
    "amit@example.com",
    "9876543211"
)

print("Adding customer:")
print(manager.add_customer(customer))

# 2. Retrieve customer
print("\nRetrieving customer:")
print(manager.get_customer("CUST002").display_details())

# 3. Update customer
print("\nUpdating customer:")
print(manager.update_customer(
    "CUST002",
    name="Amit Sharma"
))

# 4. Verify update
print("\nUpdated customer:")
print(manager.get_customer("CUST002").display_details())

# 5. Create a fresh manager to test persistence
new_manager = CustomerManager(
    customer_repository=CustomerRepository()
)

print("\nRetrieving customer using a new manager:")
print(new_manager.get_customer("CUST002").display_details())
