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
def api_environment():

    suffix = uuid4().hex[:8].upper()

    customer_id = f"CUST{suffix}"
    account_1 = f"ACC1{suffix}"
    account_2 = f"ACC2{suffix}"

    customer_repo = CustomerRepository()
    account_repo = AccountRepository()
    auth_repo = AuthRepository()

    customer = Customer(
        customer_id,
        "API Test Customer",
        f"{suffix.lower()}@example.com",
        "9876543210"
    )

    customer_repo.add_customer(customer)

    account_repo.add_account(
        Account(account_1, customer_id, 1000)
    )

    account_repo.add_account(
        Account(account_2, customer_id, 500)
    )

    password = "TestPassword#2026"

    auth_repo.create_user(
        customer_id,
        password,
        role="ADMIN"
    )

    app = create_app()
    app.config["TESTING"] = True

    client = app.test_client()

    login_response = client.post(
        "/api/auth/login",
        json={
            "email": customer.email,
            "password": password
        }
    )

    assert login_response.status_code == 200

    token = login_response.json["data"]["access_token"]

    headers = {
        "Authorization": f"Bearer {token}"
    }

    yield client, account_1, account_2, headers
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

def test_financial_system_api(api_environment):

    client, account_1, account_2, headers = api_environment

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json["status"] == "success"

    response = client.get(f"/api/accounts/{account_1}")

    assert response.status_code == 401

    response = client.get(
        f"/api/accounts/{account_1}",
        headers=headers
    )

    assert response.status_code == 200

    assert Decimal(
        response.json["data"]["balance"]
    ) == Decimal("1000")

    response = client.post(
        "/api/transactions/deposit",
        json={
            "account_number": account_1,
            "amount": "300"
        },
        headers=headers
    )

    assert response.status_code == 201
    assert response.json["data"]["status"] == "COMPLETED"

    response = client.post(
        "/api/transactions/withdrawal",
        json={
            "account_number": account_1,
            "amount": "100"
        },
        headers=headers
    )

    assert response.status_code == 201
    assert response.json["data"]["status"] == "COMPLETED"

    response = client.post(
        "/api/transactions/transfer",
        json={
            "source_account": account_1,
            "destination_account": account_2,
            "amount": "200"
        },
        headers=headers
    )

    assert response.status_code == 201
    assert response.json["data"]["status"] == "COMPLETED"

    response = client.get(
        f"/api/accounts/{account_1}",
        headers=headers
    )

    assert Decimal(
        response.json["data"]["balance"]
    ) == Decimal("1000")

    response = client.get(
        f"/api/accounts/{account_2}",
        headers=headers
    )

    assert Decimal(
        response.json["data"]["balance"]
    ) == Decimal("700")

    response = client.get(
        f"/api/accounts/{account_1}/transactions",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json["count"] == 3

    response = client.get(
        "/api/reports/summary",
        headers=headers
    )

    assert response.status_code == 200
    assert "total_volume" in response.json["data"]

    response = client.get(
        "/api/reports/fraud",
        headers=headers
    )

    assert response.status_code == 200
    assert "risk_distribution" in response.json["data"]

    response = client.post(
        "/api/transactions/deposit",
        json={
            "account_number": account_1,
            "amount": "invalid"
        },
        headers=headers
    )

    assert response.status_code == 400

    response = client.post(
        "/api/transactions/withdrawal",
        json={
            "account_number": account_1,
            "amount": "50000"
        },
        headers=headers
    )

    assert response.status_code == 400

    response = client.get(
        "/api/accounts/INVALID_ACCOUNT",
        headers=headers
    )

    assert response.status_code == 404

    print("\nAll authenticated API integration tests passed!")