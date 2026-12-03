class CustomerManager:

    def __init__(self):
        self.customers = {}

    def add_customer(self, customer):
        if customer.customer_id in self.customers:
            return False

        self.customers[customer.customer_id] = customer
        return True

    def get_customer(self, customer_id):
        return self.customers.get(customer_id)

    def update_customer(self, customer_id, name=None, email=None, phone=None):
        customer = self.get_customer(customer_id)

        if customer is None:
            return False

        if name is not None:
            customer.name = name

        if email is not None:
            customer.email = email

        if phone is not None:
            customer.phone = phone

        return True

    def delete_customer(self, customer_id):
        if customer_id not in self.customers:
            return False

        del self.customers[customer_id]
        return True

    def display_all_customers(self):
        for customer in self.customers.values():
            customer.display_details()
