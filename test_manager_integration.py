
from uuid import uuid4

from app.customers.customer import Customer
from app.accounts.account import Account
from app.transactions.transaction import DepositTransaction

from app.customers.customer_manager import CustomerManager
from app.accounts.account_manager import AccountManager
from app.transactions.transaction_manager import TransactionManager

from database.repositories.customer_repository import CustomerRepository
from database.repositories.account_repository import AccountRepository
from database.repositories.transaction_repository import TransactionRepository


# Initialize repositories
customer_repo = CustomerRepository()
account_repo = AccountRepository()
transaction_repo = TransactionRepository()

# Initialize managers
customer_manager = CustomerManager(customer_repo)

account_manager = AccountManager(
    customer_manager,
    account_repo
)

transaction_manager = TransactionManager(transaction_repo)

# Generate unique test records
test_id = uuid4().hex[:8].upper()

customer_id = f"CUST{test_id}"
account_number = f"ACC{test_id}"

# 1. Add customer
customer = Customer(
    customer_id,
    "Integration Test",
    f"{test_id.lower()}@example.com",
    "9876543210"
)

print("Customer inserted:", customer_manager.add_customer(customer))

# 2. Add account
account = Account(
    account_number,
    customer_id,
    5000
)

print("Account inserted:", account_manager.add_account(account))

# 3. Retrieve account
print("\nAccount details:")
print(account_manager.get_account(account_number).balance)

# 4. Add transaction
transaction = DepositTransaction(300, account_number)

print(
    "\nTransaction inserted:",
    transaction_manager.add_transaction(transaction)
)

# 5. Retrieve transaction
print("\nTransaction details:")
print(transaction_manager.get_transaction(transaction.transaction_id).amount)

# 6. Test database persistence with fresh managers
fresh_customer_manager = CustomerManager(CustomerRepository())

fresh_account_manager = AccountManager(
    fresh_customer_manager,
    AccountRepository()
)

fresh_transaction_manager = TransactionManager(TransactionRepository())

print("\nPersistence verification:")

print(
    "Customer:",
    fresh_customer_manager.get_customer(customer_id).name
)

print(
    "Account balance:",
    fresh_account_manager.get_account(account_number).balance
)

print(
    "Transaction:",
    fresh_transaction_manager.get_transaction(
        transaction.transaction_id
    ).amount
)

print("\nAll integration checks completed!")
