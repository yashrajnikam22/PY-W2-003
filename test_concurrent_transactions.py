
from uuid import uuid4
from decimal import Decimal
from concurrent.futures import ThreadPoolExecutor

from app.customers.customer import Customer
from app.accounts.account import Account

from app.customers.customer_manager import CustomerManager
from app.accounts.account_manager import AccountManager
from app.transactions.transaction_manager import TransactionManager
from app.transactions.transaction_executor import TransactionExecutor
from app.transactions.transaction import DepositTransaction

from database.repositories.customer_repository import CustomerRepository
from database.repositories.account_repository import AccountRepository
from database.repositories.transaction_repository import TransactionRepository


def execute_concurrent_deposit(account_number, amount):

    # Each worker gets its own managers and database repositories.
    customer_manager = CustomerManager(CustomerRepository())
    account_manager = AccountManager(
        customer_manager,
        AccountRepository()
    )
    transaction_manager = TransactionManager(TransactionRepository())

    executor = TransactionExecutor(
        account_manager,
        transaction_manager
    )

    transaction = DepositTransaction(amount, account_number)

    executor.execute_deposit(transaction)

    return transaction.status


def test_concurrent_transactions():

    suffix = uuid4().hex[:8].upper()

    customer_id = f"CUST{suffix}"
    account_number = f"ACC{suffix}"

    customer_repo = CustomerRepository()
    account_repo = AccountRepository()

    customer_manager = CustomerManager(customer_repo)
    account_manager = AccountManager(customer_manager, account_repo)

    customer = Customer(
        customer_id,
        "Concurrent Test Customer",
        f"{suffix.lower()}@example.com",
        "9876543210"
    )

    customer_manager.add_customer(customer)

    account = Account(account_number, customer_id, 1000)
    account_manager.add_account(account)

    # Execute 8 deposits simultaneously.
    with ThreadPoolExecutor(max_workers=8) as executor:

        results = list(
            executor.map(
                lambda _: execute_concurrent_deposit(account_number, 100),
                range(8)
            )
        )

    # Verify all transactions completed.
    assert results.count("COMPLETED") == 8

    # Verify the final PostgreSQL balance.
    final_account = account_repo.get_account(account_number)

    assert final_account["balance"] == Decimal("1800")

    print("\nConcurrent transaction test passed!")
    print("Successful deposits: 8")
    print("Amount per deposit: 100")
    print("Initial balance: 1000")
    print("Final balance: 1800")


if __name__ == "__main__":
    test_concurrent_transactions()
