class AccountManager:

    def __init__(self, customer_manager):
        self.accounts = {}
        self.customer_manager = customer_manager

    def add_account(self, account):
        if account.account_number in self.accounts:
            return False

        customer = self.customer_manager.get_customer(
            account.customer_id
        )

        if customer is None:
            return False
        
        self.accounts[account.account_number] = account

        customer.add_account(account.account_number)

        return True

    def get_account(self, account_number):

        return self.accounts.get(account_number)

    def get_customer_accounts(self, customer_id):

        return [
            account
            for account in self.accounts.values()
            if account.customer_id == customer_id
        ]
