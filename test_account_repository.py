
from uuid import uuid4
from decimal import Decimal

from app.customers.customer import Customer
from app.accounts.account import Account

from database.repositories.customer_repository import CustomerRepository
from database.repositories.account_repository import AccountRepository


def test_account_repository():

    customer_repo = CustomerRepository()
    account_repo = AccountRepository()

    suffix = uuid4().hex[:8].upper()

    customer_id = f"CUST{suffix}"
    account_number = f"ACC{suffix}"

    customer = Customer(
        customer_id,
        "Account Test Customer",
        f"{suffix.lower()}@example.com",
        "9876543210"
    )

    try:
        customer_repo.add_customer(customer)

        account = Account(account_number, customer_id, 5000)

        result = account_repo.add_account(account)

        assert result == account_number

        saved_account = account_repo.get_account(account_number)

        assert saved_account is not None
        assert saved_account["balance"] == Decimal("5000")

        # Test balance update.
        account_repo.update_balance(account_number, Decimal("7500"))

        updated_account = account_repo.get_account(account_number)

        assert updated_account["balance"] == Decimal("7500")

        print("Account repository test passed!")

    finally:
        account_repo.delete_account(account_number)
        customer_repo.delete_customer(customer_id)
