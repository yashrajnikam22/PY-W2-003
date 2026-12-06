
from uuid import uuid4
from decimal import Decimal

from app.customers.customer import Customer
from app.accounts.account import Account
from app.transactions.transaction import TransferTransaction

from app.customers.customer_manager import CustomerManager
from app.accounts.account_manager import AccountManager
from app.transactions.transaction_manager import TransactionManager
from app.transactions.transaction_executor import TransactionExecutor

from database.repositories.customer_repository import CustomerRepository
from database.repositories.account_repository import AccountRepository
from database.repositories.transaction_repository import TransactionRepository


def test_transaction_rollback():

    suffix = uuid4().hex[:8].upper()

    customer_id = f"CUST{suffix}"
    account_1_id = f"ACC1{suffix}"
    account_2_id = f"ACC2{suffix}"

    customer_repo = CustomerRepository()
    account_repo = AccountRepository()
    transaction_repo = TransactionRepository()

    customer_manager = CustomerManager(customer_repo)
    account_manager = AccountManager(customer_manager, account_repo)
    transaction_manager = TransactionManager(transaction_repo)

    executor = TransactionExecutor(account_manager, transaction_manager)

    customer = Customer(
        customer_id,
        "Rollback Test Customer",
        f"{suffix.lower()}@example.com",
        "9876543210"
    )

    customer_manager.add_customer(customer)

    account_1 = Account(account_1_id, customer_id, 1000)
    account_2 = Account(account_2_id, customer_id, 2000)

    account_manager.add_account(account_1)
    account_manager.add_account(account_2)

    # Attempt to transfer more money than available.
    transfer = TransferTransaction(
        5000,
        account_1_id,
        account_2_id
    )

    try:
        executor.execute_transfer(transfer)
    except ValueError as error:
        print("Expected transaction failure:", error)

    # Verify PostgreSQL balances remain unchanged.
    source = account_repo.get_account(account_1_id)
    destination = account_repo.get_account(account_2_id)

    assert source["balance"] == Decimal("1000")
    assert destination["balance"] == Decimal("2000")

    # Verify failed transaction was recorded.
    saved_transaction = transaction_repo.get_transaction(
        transfer.transaction_id
    )

    assert saved_transaction is not None
    assert saved_transaction["status"] == "FAILED"

    print("\nRollback test passed!")
    print("Source balance: 1000")
    print("Destination balance: 2000")
    print("Failed transaction successfully recorded.")


if __name__ == "__main__":
    test_transaction_rollback()
