
from uuid import uuid4
from decimal import Decimal

from app.customers.customer import Customer
from app.accounts.account import Account
from app.transactions.transaction import (
    DepositTransaction,
    WithdrawalTransaction,
    TransferTransaction
)

from app.customers.customer_manager import CustomerManager
from app.accounts.account_manager import AccountManager
from app.transactions.transaction_manager import TransactionManager
from app.transactions.transaction_executor import TransactionExecutor

from database.repositories.customer_repository import CustomerRepository
from database.repositories.account_repository import AccountRepository
from database.repositories.transaction_repository import TransactionRepository


def test_atomic_transactions():

    suffix = uuid4().hex[:8].upper()

    customer_id = f"CUST{suffix}"
    account_1_id = f"ACC1{suffix}"
    account_2_id = f"ACC2{suffix}"

    # Initialize repositories.
    customer_repo = CustomerRepository()
    account_repo = AccountRepository()
    transaction_repo = TransactionRepository()

    # Initialize managers.
    customer_manager = CustomerManager(customer_repo)
    account_manager = AccountManager(customer_manager, account_repo)
    transaction_manager = TransactionManager(transaction_repo)

    executor = TransactionExecutor(account_manager, transaction_manager)

    # Create customer and two accounts.
    customer = Customer(
        customer_id,
        "Atomic Test Customer",
        f"{suffix.lower()}@example.com",
        "9876543210"
    )

    assert customer_manager.add_customer(customer)

    account_1 = Account(account_1_id, customer_id, 5000)
    account_2 = Account(account_2_id, customer_id, 5000)

    assert account_manager.add_account(account_1)
    assert account_manager.add_account(account_2)

    # 1. Test deposit.
    deposit = DepositTransaction(300, account_1_id)
    executor.execute_deposit(deposit)

    assert deposit.status == "COMPLETED"
    assert account_repo.get_account(account_1_id)["balance"] == Decimal("5300")

    # 2. Test withdrawal.
    withdrawal = WithdrawalTransaction(100, account_1_id)
    executor.execute_withdrawal(withdrawal)

    assert withdrawal.status == "COMPLETED"
    assert account_repo.get_account(account_1_id)["balance"] == Decimal("5200")

    # 3. Test transfer.
    transfer = TransferTransaction(200, account_1_id, account_2_id)
    executor.execute_transfer(transfer)

    assert transfer.status == "COMPLETED"
    assert account_repo.get_account(account_1_id)["balance"] == Decimal("5000")
    assert account_repo.get_account(account_2_id)["balance"] == Decimal("5200")

    # 4. Verify transactions were saved in PostgreSQL.
    assert transaction_repo.get_transaction(deposit.transaction_id) is not None
    assert transaction_repo.get_transaction(withdrawal.transaction_id) is not None
    assert transaction_repo.get_transaction(transfer.transaction_id) is not None

    print("\nAll atomic transaction tests passed!")
    print("Deposit: 300")
    print("Withdrawal: 100")
    print("Transfer: 200")
    print("Account 1 final balance: 5000")
    print("Account 2 final balance: 5200")
    print("All three transactions saved in PostgreSQL.")


if __name__ == "__main__":
    test_atomic_transactions()
