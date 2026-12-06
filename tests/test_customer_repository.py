
from uuid import uuid4

from app.customers.customer import Customer
from database.repositories.customer_repository import CustomerRepository


def test_customer_repository():

    repository = CustomerRepository()

    suffix = uuid4().hex[:8].upper()

    customer = Customer(
        f"CUST{suffix}",
        "Test Customer",
        f"{suffix.lower()}@example.com",
        "9876543210"
    )

    try:
        result = repository.add_customer(customer)

        assert result == customer.customer_id

        saved_customer = repository.get_customer(customer.customer_id)

        assert saved_customer is not None
        assert saved_customer["name"] == "Test Customer"

        print("Customer repository test passed!")

    finally:
        repository.delete_customer(customer.customer_id)
