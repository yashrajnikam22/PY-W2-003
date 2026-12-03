from decimal import Decimal

class TransactionManager:

    def __init__(self):
        self.transactions = {}

    def add_transaction(self, transaction):
        if transaction.transaction_id in self.transactions:
            return False

        self.transactions[transaction.transaction_id] = transaction

        return True

    def get_transaction(self, transaction_id):

        return self.transactions.get(transaction_id)

    def get_all_transactions(self):

        return list(self.transactions.values())

    def get_account_transactions(self, account_number):
        result = []

        for transaction in self.transactions.values():

            if (
                transaction.source_account == account_number
                or transaction.destination_account == account_number):
                result.append(transaction)

        return result

    def get_transactions_by_type(self, transaction_type):

        return [
            transaction
            for transaction in self.transactions.values()
            if transaction.transaction_type.upper() == transaction_type.upper()
        ]


    def calculate_total_by_type(self, transaction_type):

        transactions = self.get_transactions_by_type(transaction_type)

        total = sum(
            (transaction.amount for transaction in transactions),
            Decimal("0")
        )

        return total
