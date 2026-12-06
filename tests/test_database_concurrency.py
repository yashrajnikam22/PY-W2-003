from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4
from decimal import Decimal
import pytest
from app.customers.customer import Customer
from app.customers.customer_manager import CustomerManager
from app.accounts.account import Account
from app.accounts.account_manager import AccountManager
from app.transactions.transaction import WithdrawalTransaction
from app.transactions.transaction_manager import TransactionManager
from app.transactions.transaction_executor import TransactionExecutor
from database.repositories.customer_repository import CustomerRepository
from database.repositories.account_repository import AccountRepository
from database.repositories.transaction_repository import TransactionRepository
from database.connection import get_connection

@pytest.fixture
def concurrency_environment():

    suffix = uuid4().hex[:8].upper()

    customer_id = f"CUST{suffix}"
    account_number = f"ACC{suffix}"

    customer_repo = CustomerRepository()
    account_repo = AccountRepository()

    customer_manager = CustomerManager(customer_repo)

    customer = Customer(
        customer_id,
        "Concurrency Test Customer",
        f"concurrency_{suffix.lower()}@example.com",
        "9876543210"
    )

    assert customer_manager.add_customer(customer)

    account_manager = AccountManager(
        customer_manager,
        account_repo
    )

    assert account_manager.add_account(
        Account(account_number, customer_id, 1000)
    )

    yield {
        "account_number": account_number,
        "account_repo": account_repo,
        "customer_id": customer_id
    }

    connection = get_connection()

    try:
        with connection:
            with connection.cursor() as cursor:

                cursor.execute(
                    """
                    DELETE FROM transactions
                    WHERE source_account = %s
                       OR destination_account = %s;
                    """,
                    (account_number, account_number)
                )

                cursor.execute(
                    """
                    DELETE FROM accounts
                    WHERE account_number = %s;
                    """,
                    (account_number,)
                )

                cursor.execute(
                    """
                    DELETE FROM customers
                    WHERE customer_id = %s;
                    """,
                    (customer_id,)
                )

    finally:
        connection.close()


def execute_concurrent_withdrawal(account_number):
    customer_manager = CustomerManager(CustomerRepository())

    account_manager = AccountManager(
        customer_manager,
        AccountRepository()
    )

    transaction_manager = TransactionManager(
        TransactionRepository()
    )

    executor = TransactionExecutor(
        account_manager,
        transaction_manager
    )

    transaction = WithdrawalTransaction(
        Decimal("300"),
        account_number
    )

    try:
        executor.execute_withdrawal(transaction)
        return transaction.status

    except Exception:
        return transaction.status


def test_concurrent_database_withdrawals(concurrency_environment):

    account_number = concurrency_environment["account_number"]
    account_repo = concurrency_environment["account_repo"]

    with ThreadPoolExecutor(max_workers=4) as pool:

        results = list(
            pool.map(
                lambda _: execute_concurrent_withdrawal(account_number),
                range(4)
            )
        )

    successful = results.count("COMPLETED")
    failed = results.count("FAILED")

    final_account = account_repo.get_account(account_number)

    transaction_repo = TransactionRepository()

    saved_transactions = (
        transaction_repo.get_account_transactions(account_number)
    )

    assert successful == 3
    assert failed == 1

    assert final_account["balance"] == Decimal("100.00")

    assert len(saved_transactions) == 4

    assert sum(
        transaction["status"] == "COMPLETED"
        for transaction in saved_transactions
    ) == 3

    assert sum(
        transaction["status"] == "FAILED"
        for transaction in saved_transactions
    ) == 1

    print("\nPostgreSQL concurrency test passed!")
    print(f"Successful withdrawals: {successful}")
    print(f"Failed withdrawals: {failed}")
    print(f"Final balance: {final_account['balance']}")
    