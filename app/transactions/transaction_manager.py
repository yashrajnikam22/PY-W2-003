from decimal import Decimal
from app.transactions.transaction import DepositTransaction,WithdrawalTransaction,TransferTransaction
from database.repositories.transaction_repository import TransactionRepository

class TransactionManager:

    def __init__(self, transaction_repository=None):
        self.transactions = {}
        self.transaction_repository = transaction_repository

    def add_transaction(self, transaction):
        if self.get_transaction(transaction.transaction_id) is not None:
            return False

        if self.transaction_repository is not None:
            self.transaction_repository.add_transaction(transaction)

        self.transactions[transaction.transaction_id] = transaction
        return True

    def get_transaction(self, transaction_id):
        transaction = self.transactions.get(transaction_id)

        if transaction is not None:
            return transaction

        if self.transaction_repository is not None:
            data = self.transaction_repository.get_transaction(
                transaction_id
            )

            if data is None:
                return None

            transaction = self._build_transaction(data)
            self.transactions[transaction_id] = transaction

            return transaction

        return None

    def get_all_transactions(self):
        if self.transaction_repository is not None:
            records = self.transaction_repository.get_all_transactions()

            for data in records:
                transaction_id = data["transaction_id"]

                if transaction_id not in self.transactions:
                    self.transactions[transaction_id] = (
                        self._build_transaction(data)
                    )

        return list(self.transactions.values())

    def get_account_transactions(self, account_number):
        if self.transaction_repository is not None:
            records = (
                self.transaction_repository.get_account_transactions(
                    account_number
                )
            )

            for data in records:
                transaction_id = data["transaction_id"]

                if transaction_id not in self.transactions:
                    self.transactions[transaction_id] = (
                        self._build_transaction(data)
                    )

        return [
            transaction
            for transaction in self.transactions.values()
            if (
                transaction.source_account == account_number
                or transaction.destination_account == account_number
            )
        ]

    def get_transactions_by_type(self, transaction_type):
        return [
            transaction
            for transaction in self.get_all_transactions()
            if transaction.transaction_type.upper()
            == transaction_type.upper()
        ]

    def calculate_total_by_type(self, transaction_type):
        transactions = self.get_transactions_by_type(transaction_type)

        return sum(
            (transaction.amount for transaction in transactions),
            Decimal("0")
        )

    def update_transaction(self, transaction):
        if self.transaction_repository is not None:
            updated = self.transaction_repository.update_transaction(
                transaction
            )

            if not updated:
                return False

        self.transactions[transaction.transaction_id] = transaction
        return True

    @staticmethod
    def _build_transaction(data):
        transaction_type = data["transaction_type"].upper()

        if transaction_type == "DEPOSIT":
            transaction = DepositTransaction(
                data["amount"],
                data["destination_account"]
            )

        elif transaction_type == "WITHDRAWAL":
            transaction = WithdrawalTransaction(
                data["amount"],
                data["source_account"]
            )

        elif transaction_type == "TRANSFER":
            transaction = TransferTransaction(
                data["amount"],
                data["source_account"],
                data["destination_account"]
            )

        else:
            raise ValueError(
                f"Unsupported transaction type: {transaction_type}"
            )

        transaction.transaction_id = data["transaction_id"]
        transaction.timestamp = data["timestamp"]
        transaction.status = data["status"]
        transaction.risk_score = data["risk_score"]
        transaction.risk_level = data["risk_level"]
        transaction.fraud_reasons = data["fraud_reasons"] or []

        return transaction
