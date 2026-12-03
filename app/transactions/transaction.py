from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4

class Transaction:
    def __init__(self, amount, transaction_type, source_account = None, destination_account = None):
        self.transaction_id = str(uuid4())
        self.amount = Decimal(str(amount))

        if not self.amount.is_finite() or self.amount <= 0:
            raise ValueError("Transaction amount must be positive.")

        self.transaction_type = transaction_type.upper()

        allowed_types = ["DEPOSIT","WITHDRAWAL","TRANSFER"]

        if self.transaction_type not in allowed_types:
            raise ValueError("Invalid Transaction type.")
        
        self.source_account = source_account
        self.destination_account = destination_account

        self.timestamp = datetime.now(timezone.utc)
        self.status = "PENDING"

    def display_transaction(self):
        print(f"Transaction ID: {self.transaction_id}")
        print(f"Transaction Type: {self.transaction_type}")
        print(f"Amount: {self.amount}")
        print(f"Status: {self.status}")
        print(f"Timestamp: {self.timestamp}")


class DepositTransaction(Transaction):
    def __init__(self, amount, destination_account):
        super().__init__(amount,"DEPOSIT",destination_account=destination_account)

    def get_description(self):
        return "Money deposited into an account"

class WithdrawalTransaction(Transaction):
    def __init__(self, amount, source_account):
        super().__init__(amount,"WITHDRAWAL",source_account=source_account)

    def get_description(self):
        return "Money withdrawn from an account"

class TransferTransaction(Transaction):

    def __init__(self, amount, source_account, destination_account):
        super().__init__(amount,"TRANSFER",source_account=source_account,destination_account=destination_account)

    def get_description(self):
        return "Money transferred between accounts"