
class Customer:

    def __init__(self, customer_id, name, email, phone):
        self.customer_id = customer_id
        self.name = name
        self.email = email
        self.phone = phone
        self.accounts = []

    def add_account(self, account_number):
        if account_number not in self.accounts:
            self.accounts.append(account_number)

    def display_details(self):
        print("Customer ID:", self.customer_id)
        print("Name:", self.name)
        print("Email:", self.email)
        print("Phone:", self.phone)
        print("Accounts:", self.accounts)
