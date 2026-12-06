from database.repositories.customer_repository import CustomerRepository
from app.customers.customer import Customer

class CustomerManager:

    def __init__(self, customer_repository=None):
        self.customers = {}
        self.customer_repository = customer_repository

    def add_customer(self, customer):
        if self.get_customer(customer.customer_id) is not None:
            return False

        if self.customer_repository is not None:
            self.customer_repository.add_customer(customer)

        self.customers[customer.customer_id] = customer
        return True

    def get_customer(self, customer_id):
        customer = self.customers.get(customer_id)

        if customer is not None:
            return customer

        if self.customer_repository is not None:
            customer_data = self.customer_repository.get_customer(
                customer_id
            )

            if customer_data is None:
                return None

            customer = Customer(
                customer_data["customer_id"],
                customer_data["name"],
                customer_data["email"],
                customer_data["phone"]
            )

            self.customers[customer_id] = customer
            return customer

        return None

    def update_customer(self, customer_id, name=None, email=None, phone=None):
        customer = self.get_customer(customer_id)

        if customer is None:
            return False

        original_values = (
            customer.name,
            customer.email,
            customer.phone
        )

        if name is not None:
            customer.name = name

        if email is not None:
            customer.email = email

        if phone is not None:
            customer.phone = phone

        try:
            if self.customer_repository is not None:
                self.customer_repository.update_customer(customer)

            return True

        except Exception:
            (
                customer.name,
                customer.email,
                customer.phone
            ) = original_values

            raise

    def delete_customer(self, customer_id):
        customer = self.get_customer(customer_id)

        if customer is None:
            return False
        
        if self.customer_repository is not None:
            deleted = self.customer_repository.delete_customer(
                customer_id
            )

            if not deleted:
                return False

        del self.customers[customer_id]
        return True

    def display_all_customers(self):
        if self.customer_repository is not None:
            customer_records = (
                self.customer_repository.get_all_customers()
            )

            for record in customer_records:
                customer_id = record["customer_id"]

                if customer_id not in self.customers:
                    self.customers[customer_id] = Customer(
                        record["customer_id"],
                        record["name"],
                        record["email"],
                        record["phone"]
                    )

        for customer in self.customers.values():
            customer.display_details()