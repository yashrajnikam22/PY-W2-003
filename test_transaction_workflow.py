
from decimal import Decimal

from database.repositories.customer_repository import CustomerRepository
from database.repositories.account_repository import AccountRepository
from database.repositories.transaction_repository import TransactionRepository

from app.customers.customer_manager import CustomerManager
from app.accounts.account_manager import AccountManager
from app.transactions.transaction_manager import TransactionManager
from app.transactions.transaction_executor import TransactionExecutor

from app.transactions.transaction import (
    DepositTransaction,
    WithdrawalTransaction,
    TransferTransaction,
)


def main():
    # 1. Initialize repositories
    customer_repository = CustomerRepository()
    account_repository = AccountRepository()
    transaction_repository = TransactionRepository()

    # 2. Initialize managers
    customer_manager = CustomerManager(customer_repository)

    account_manager = AccountManager(
        customer_manager,
        account_repository
    )

    transaction_manager = TransactionManager(
        transaction_repository
    )

    # 3. Load test accounts
    source_account = account_manager.get_account("ACC001")
    destination_account = account_manager.get_account("ACC019AFAE1")

    if source_account is None or destination_account is None:
        raise ValueError("One or both test accounts were not found.")

    if source_account.status != "Active" or destination_account.status != "Active":
        raise ValueError("Both test accounts must be active.")

    # 4. Capture initial balances
    initial_source = Decimal(str(source_account.balance))
    initial_destination = Decimal(str(destination_account.balance))

    print("Initial balances:")
    print("ACC001:", initial_source)
    print("ACC019AFAE1:", initial_destination)

    # 5. Initialize executor
    executor = TransactionExecutor(
        account_manager,
        transaction_manager
    )

    # 6. Deposit ₹500
    print("\nExecuting deposit...")

    deposit = DepositTransaction(
        Decimal("500.00"),
        "ACC001"
    )

    executor.execute_deposit(deposit)
    print("Deposit completed:", deposit.status)

    # 7. Withdraw ₹100
    print("\nExecuting withdrawal...")

    withdrawal = WithdrawalTransaction(
        Decimal("100.00"),
        "ACC001"
    )

    executor.execute_withdrawal(withdrawal)
    print("Withdrawal completed:", withdrawal.status)

    # 8. Transfer ₹200
    print("\nExecuting transfer...")

    transfer = TransferTransaction(
        Decimal("200.00"),
        "ACC001",
        "ACC019AFAE1"
    )

    executor.execute_transfer(transfer)
    print("Transfer completed:", transfer.status)

    # 9. Reload balances from PostgreSQL
    updated_source = account_repository.get_account("ACC001")
    updated_destination = account_repository.get_account("ACC019AFAE1")

    actual_source = Decimal(str(updated_source["balance"]))
    actual_destination = Decimal(str(updated_destination["balance"]))

    expected_source = initial_source + Decimal("200.00")
    expected_destination = initial_destination + Decimal("200.00")

    print("\nFinal balances:")
    print("ACC001:", actual_source)
    print("ACC019AFAE1:", actual_destination)

    # 10. Verify balances and transaction statuses
    assert actual_source == expected_source, "Source balance mismatch!"
    assert actual_destination == expected_destination, "Destination balance mismatch!"

    assert deposit.status == "COMPLETED"
    assert withdrawal.status == "COMPLETED"
    assert transfer.status == "COMPLETED"

    print("\nAll transaction workflow checks passed!")


if __name__ == "__main__":
    main()
