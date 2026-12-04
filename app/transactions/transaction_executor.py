from decimal import Decimal
from app.transactions.transaction import DepositTransaction,WithdrawalTransaction,TransferTransaction
from app.accounts.account_manager import AccountManager
from app.transactions.transaction_manager import TransactionManager
from app.fraud_detection.risk_analyzer import RiskAnalyzer
from app.fraud_detection.fraud_rules import BLOCK_RISK_LEVELS

class TransactionExecutor:
    def __init__(self, account_manager, transaction_manager):
        self.account_manager = account_manager
        self.transaction_manager = transaction_manager
        self.risk_analyzer = RiskAnalyzer()

    def execute_deposit(self, transaction):
        
        if transaction.status != "PENDING":
            raise ValueError("Transaction has already been processed.")
        try:
            risk_result = self.risk_analyzer.analyze_transaction(transaction,self.transaction_manager.get_all_transactions())

            transaction.risk_score = risk_result["risk_score"]
            transaction.risk_level = risk_result["risk_level"]
            transaction.fraud_reasons = risk_result["reasons"]

            if transaction.risk_level in BLOCK_RISK_LEVELS:
                raise ValueError(
                    f"Transaction blocked due to {transaction.risk_level} risk."
                )

            account = self.account_manager.get_account(transaction.destination_account)

            if account is None:
                raise ValueError("Destination account not found.")

            if account.status != "Active":
                raise ValueError("Destination account is not active.")

            account.deposit(transaction.amount)

            transaction.status = "COMPLETED"
            self.transaction_manager.add_transaction(transaction)

            return transaction

        except Exception:
            transaction.status = "FAILED"
            self.transaction_manager.add_transaction(transaction)
            raise

    def execute_withdrawal(self, transaction):
        
        if transaction.status != "PENDING":
            raise ValueError("Transaction has already been processed.")
        try:
            risk_result = self.risk_analyzer.analyze_transaction(transaction,self.transaction_manager.get_all_transactions())

            transaction.risk_score = risk_result["risk_score"]
            transaction.risk_level = risk_result["risk_level"]
            transaction.fraud_reasons = risk_result["reasons"]

            if transaction.risk_level in BLOCK_RISK_LEVELS:
                raise ValueError(
                    f"Transaction blocked due to {transaction.risk_level} risk."
                )
            
            account = self.account_manager.get_account(transaction.source_account)

            if account is None:
                raise ValueError("Source account not found.")

            if account.status != "Active":
                raise ValueError("Source account is not active.")

            account.withdraw(transaction.amount)
            transaction.status = "COMPLETED"

            self.transaction_manager.add_transaction(transaction)

            return transaction

        except Exception:
            transaction.status = "FAILED"
            self.transaction_manager.add_transaction(transaction)
            raise

    def execute_transfer(self, transaction):
        
        if transaction.status != "PENDING":
            raise ValueError("Transaction has already been processed.")
        try:
            risk_result = self.risk_analyzer.analyze_transaction(transaction,self.transaction_manager.get_all_transactions())

            transaction.risk_score = risk_result["risk_score"]
            transaction.risk_level = risk_result["risk_level"]
            transaction.fraud_reasons = risk_result["reasons"]

            if transaction.risk_level in BLOCK_RISK_LEVELS:
                raise ValueError(
                    f"Transaction blocked due to {transaction.risk_level} risk."
                )

            source_account = self.account_manager.get_account(transaction.source_account)
            destination_account = self.account_manager.get_account(transaction.destination_account)

            if source_account is None:
                raise ValueError("Source account not found.")

            if destination_account is None:
                raise ValueError("Destination account not found.")

            if source_account.account_number == destination_account.account_number:
                raise ValueError("Cannot transfer to the same account.")

            if source_account.status != "Active":
                raise ValueError("Source account is not active.")

            if destination_account.status != "Active":
                raise ValueError("Destination account is not active.")

            if transaction.amount > source_account.balance:
                raise ValueError("Insufficient balance!")

            source_account.withdraw(transaction.amount)

            try:
                destination_account.deposit(transaction.amount)
            except Exception:
                source_account.deposit(transaction.amount)
                raise
            
            transaction.status = "COMPLETED"

            self.transaction_manager.add_transaction(transaction)

            return transaction

        except Exception:
            transaction.status = "FAILED"
            self.transaction_manager.add_transaction(transaction)
            raise