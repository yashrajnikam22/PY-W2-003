from datetime import timedelta

from app.fraud_detection.fraud_rules import (LARGE_TRANSACTION_LIMIT,MAX_TRANSACTIONS,TIME_WINDOW_MINUTES,MAX_FAILED_TRANSACTIONS)

class FraudDetector:

    def check_large_transaction(self, transaction):

        return transaction.amount > LARGE_TRANSACTION_LIMIT

    def check_transaction_velocity(self, transaction, transaction_history):

        account_number = (transaction.source_account or transaction.destination_account)

        if account_number is None:
            return False

        time_limit = transaction.timestamp - timedelta(minutes=TIME_WINDOW_MINUTES)

        recent_transactions = [
            item for item in transaction_history
            if item.transaction_id != transaction.transaction_id
            and (
                item.source_account == account_number
                or item.destination_account == account_number
            )
            and time_limit <= item.timestamp <= transaction.timestamp
        ]

        total_transactions = len(recent_transactions) + 1

        return total_transactions > MAX_TRANSACTIONS

    def check_repeated_failures(self, account_number, transaction_history):

        failed_transactions = [
            item for item in transaction_history
            if item.status == "FAILED"
            and (
                item.source_account == account_number
                or item.destination_account == account_number
            )
        ]

        return len(failed_transactions) > MAX_FAILED_TRANSACTIONS