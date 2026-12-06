import pytest
from uuid import uuid4
from decimal import Decimal
from app.customers.customer import Customer
from app.customers.customer_manager import CustomerManager
from app.accounts.account import Account
from app.accounts.account_manager import AccountManager
from app.transactions.transaction import DepositTransaction,WithdrawalTransaction,TransferTransaction
from app.transactions.transaction_manager import TransactionManager
from app.transactions.transaction_executor import TransactionExecutor
from database.repositories.customer_repository import CustomerRepository
from database.repositories.account_repository import AccountRepository
from database.repositories.transaction_repository import TransactionRepository
from database.connection import get_connection

@pytest.fixture
def banking_environment():

    suffix = uuid4().hex[:8].upper()

    customer_id = f"CUST{suffix}"
    account_1 = f"ACC1{suffix}"
    account_2 = f"ACC2{suffix}"

    customer_repo = CustomerRepository()
    account_repo = AccountRepository()
    transaction_repo = TransactionRepository()

    customer_manager = CustomerManager(customer_repo)
    account_manager = AccountManager(customer_manager, account_repo)
    transaction_manager = TransactionManager(transaction_repo)

    customer = Customer(
        customer_id,
        "Transaction Test Customer",
        f"transaction_{suffix.lower()}@example.com",
        "9876543210"
    )

    assert customer_manager.add_customer(customer)

    assert account_manager.add_account(
        Account(account_1, customer_id, 1000)
    )

    assert account_manager.add_account(
        Account(account_2, customer_id, 500)
    )

    executor = TransactionExecutor(
        account_manager,
        transaction_manager
    )

    yield {
        "executor": executor,
        "account_repo": account_repo,
        "transaction_repo": transaction_repo,
        "account_1": account_1,
        "account_2": account_2
    }

    connection = get_connection()

    try:
        with connection:
            with connection.cursor() as cursor:

                cursor.execute(
                    """
                    DELETE FROM transactions
                    WHERE source_account IN (%s, %s)
                       OR destination_account IN (%s, %s);
                    """,
                    (account_1, account_2, account_1, account_2)
                )

                cursor.execute(
                    """
                    DELETE FROM accounts
                    WHERE account_number IN (%s, %s);
                    """,
                    (account_1, account_2)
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

def test_database_deposit(banking_environment):

    executor = banking_environment["executor"]
    account_repo = banking_environment["account_repo"]
    account_number = banking_environment["account_1"]

    transaction = DepositTransaction(Decimal("100"), account_number)

    result = executor.execute_deposit(transaction)

    account = account_repo.get_account(account_number)

    assert result.status == "COMPLETED"
    assert account["balance"] == Decimal("1100.00")

def test_database_withdrawal(banking_environment):

    executor = banking_environment["executor"]
    account_repo = banking_environment["account_repo"]
    account_number = banking_environment["account_1"]

    transaction = WithdrawalTransaction(Decimal("200"), account_number)

    result = executor.execute_withdrawal(transaction)

    account = account_repo.get_account(account_number)

    assert result.status == "COMPLETED"
    assert account["balance"] == Decimal("800.00")

def test_database_transfer(banking_environment):

    executor = banking_environment["executor"]
    account_repo = banking_environment["account_repo"]

    source = banking_environment["account_1"]
    destination = banking_environment["account_2"]

    transaction = TransferTransaction(
        Decimal("250"),
        source,
        destination
    )

    result = executor.execute_transfer(transaction)

    source_data = account_repo.get_account(source)
    destination_data = account_repo.get_account(destination)

    assert result.status == "COMPLETED"
    assert source_data["balance"] == Decimal("750.00")
    assert destination_data["balance"] == Decimal("750.00")

def test_insufficient_balance_rolls_back(banking_environment):

    executor = banking_environment["executor"]
    account_repo = banking_environment["account_repo"]
    transaction_repo = banking_environment["transaction_repo"]

    account_number = banking_environment["account_1"]

    transaction = WithdrawalTransaction(
        Decimal("1500"),
        account_number
    )

    with pytest.raises(ValueError, match="Insufficient balance"):
        executor.execute_withdrawal(transaction)

    account = account_repo.get_account(account_number)
    saved_transaction = transaction_repo.get_transaction(
        transaction.transaction_id
    )

    assert account["balance"] == Decimal("1000.00")
    assert transaction.status == "FAILED"
    assert saved_transaction["status"] == "FAILED"


def test_duplicate_transaction_id_does_not_change_balance(
    banking_environment
):

    executor = banking_environment["executor"]
    account_repo = banking_environment["account_repo"]
    transaction_repo = banking_environment["transaction_repo"]

    account_number = banking_environment["account_1"]

    existing_transaction = DepositTransaction(
        Decimal("100"),
        account_number
    )

    existing_transaction.status = "COMPLETED"

    transaction_repo.add_transaction(existing_transaction)

    duplicate_transaction = DepositTransaction(
        Decimal("200"),
        account_number
    )

    duplicate_transaction.transaction_id = (
        existing_transaction.transaction_id
    )

    with pytest.raises(Exception):
        executor.execute_deposit(duplicate_transaction)

    account = account_repo.get_account(account_number)
    assert account["balance"] == Decimal("1000.00")
