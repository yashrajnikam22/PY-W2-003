
import pytest
from uuid import uuid4
from decimal import Decimal

from app.api.app import create_app
from app.customers.customer import Customer
from app.accounts.account import Account

from database.connection import get_connection
from database.repositories.customer_repository import CustomerRepository
from database.repositories.account_repository import AccountRepository
from database.repositories.auth_repository import AuthRepository


@pytest.fixture
def authorization_environment():

    suffix = uuid4().hex[:8].upper()

    customer_1_id = f"CUST1{suffix}"
    customer_2_id = f"CUST2{suffix}"

    account_1 = f"ACC1{suffix}"
    account_2 = f"ACC2{suffix}"

    email_1 = f"customer1_{suffix.lower()}@example.com"
    email_2 = f"customer2_{suffix.lower()}@example.com"

    password = "TestPassword#2026"

    customer_repo = CustomerRepository()
    account_repo = AccountRepository()
    auth_repo = AuthRepository()

    # Create two separate customers.
    customer_1 = Customer(
        customer_1_id,
        "Customer One",
        email_1,
        "9876543210"
    )

    customer_2 = Customer(
        customer_2_id,
        "Customer Two",
        email_2,
        "9876543211"
    )

    customer_repo.add_customer(customer_1)
    customer_repo.add_customer(customer_2)

    # Create one account for each customer.
    account_repo.add_account(
        Account(account_1, customer_1_id, 1000)
    )

    account_repo.add_account(
        Account(account_2, customer_2_id, 2000)
    )

    # Create separate CUSTOMER credentials.
    auth_repo.create_user(
        customer_1_id,
        password,
        role="CUSTOMER"
    )

    auth_repo.create_user(
        customer_2_id,
        password,
        role="CUSTOMER"
    )

    app = create_app()
    app.config["TESTING"] = True

    client = app.test_client()

    # Login customer one.
    login_1 = client.post(
        "/api/auth/login",
        json={
            "email": email_1,
            "password": password
        }
    )

    assert login_1.status_code == 200

    token_1 = login_1.json["data"]["access_token"]

    headers_1 = {
        "Authorization": f"Bearer {token_1}"
    }

    # Login customer two.
    login_2 = client.post(
        "/api/auth/login",
        json={
            "email": email_2,
            "password": password
        }
    )

    assert login_2.status_code == 200

    token_2 = login_2.json["data"]["access_token"]

    headers_2 = {
        "Authorization": f"Bearer {token_2}"
    }

    yield (
        client,
        account_1,
        account_2,
        headers_1,
        headers_2
    )

    # Clean up test data.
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
                    WHERE customer_id IN (%s, %s);
                    """,
                    (customer_1_id, customer_2_id)
                )

    finally:
        connection.close()


def test_customer_account_isolation(authorization_environment):

    (
        client,
        account_1,
        account_2,
        headers_1,
        headers_2
    ) = authorization_environment

    # 1. Customer one can access their own account.
    response = client.get(
        f"/api/accounts/{account_1}",
        headers=headers_1
    )

    assert response.status_code == 200

    # 2. Customer one cannot access customer two's account.
    response = client.get(
        f"/api/accounts/{account_2}",
        headers=headers_1
    )

    assert response.status_code == 404

    # 3. Customer one cannot access customer two's transaction history.
    response = client.get(
        f"/api/accounts/{account_2}/transactions",
        headers=headers_1
    )

    assert response.status_code == 404

    # 4. Customer one cannot deposit into customer two's account.
    response = client.post(
        "/api/transactions/deposit",
        json={
            "account_number": account_2,
            "amount": "500"
        },
        headers=headers_1
    )

    assert response.status_code == 404

    # 5. Customer one cannot transfer money to customer two's account.
    response = client.post(
        "/api/transactions/transfer",
        json={
            "source_account": account_1,
            "destination_account": account_2,
            "amount": "100"
        },
        headers=headers_1
    )

    assert response.status_code == 404

    # 6. Customer one cannot access administrator reports.
    response = client.get(
        "/api/reports/summary",
        headers=headers_1
    )

    assert response.status_code == 403

    response = client.get(
        "/api/reports/fraud",
        headers=headers_1
    )

    assert response.status_code == 403

    # 7. Customer two can access their own account.
    response = client.get(
        f"/api/accounts/{account_2}",
        headers=headers_2
    )

    assert response.status_code == 200

    # 8. Customer two cannot access customer one's account.
    response = client.get(
        f"/api/accounts/{account_1}",
        headers=headers_2
    )

    assert response.status_code == 404

    # 9. Verify that unauthorized operations did not change balances.
    account_repo = AccountRepository()

    account_1_data = account_repo.get_account(account_1)
    account_2_data = account_repo.get_account(account_2)

    assert account_1_data["balance"] == Decimal("1000")
    assert account_2_data["balance"] == Decimal("2000")

    print("\nCustomer authorization tests passed!")
    print("Customer account isolation verified!")
