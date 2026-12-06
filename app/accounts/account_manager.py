from app.accounts.account import Account
from database.repositories.account_repository import AccountRepository

class AccountManager:

    def __init__(self, customer_manager, account_repository=None):
        self.accounts = {}
        self.customer_manager = customer_manager
        self.account_repository = account_repository

    def add_account(self, account):
        if self.get_account(account.account_number) is not None:
            return False

        customer = self.customer_manager.get_customer(
            account.customer_id
        )

        if customer is None:
            return False

        if self.account_repository is not None:
            self.account_repository.add_account(account)

        self.accounts[account.account_number] = account

        if account.account_number not in customer.accounts:
            customer.add_account(account.account_number)

        return True

    def get_account(self, account_number):
        account = self.accounts.get(account_number)

        if account is not None:
            return account

        if self.account_repository is not None:
            data = self.account_repository.get_account(account_number)

            if data is None:
                return None

            account = Account(
                data["account_number"],
                data["customer_id"],
                data["balance"]
            )

            account.status = data["status"]
            self.accounts[account_number] = account

            customer = self.customer_manager.get_customer(
                account.customer_id
            )

            if customer is not None and account_number not in customer.accounts:
                customer.add_account(account_number)

            return account

        return None

    def get_customer_accounts(self, customer_id):
        if self.account_repository is not None:
            records = self.account_repository.get_accounts_by_customer(
                customer_id
            )

            for data in records:
                account_number = data["account_number"]

                if account_number not in self.accounts:
                    account = Account(
                        account_number,
                        data["customer_id"],
                        data["balance"]
                    )

                    account.status = data["status"]
                    self.accounts[account_number] = account

        return [
            account
            for account in self.accounts.values()
            if account.customer_id == customer_id
        ]
