from decimal import Decimal, InvalidOperation
from datetime import datetime

VALID_TRANSACTION_TYPES = {"DEPOSIT","WITHDRAWAL","TRANSFER"}

def validate_transaction(transaction):
    required_fields = [
        "transaction_id",
        "customer_id",
        "amount",
        "transaction_type",
        "timestamp"
    ]

    for field in required_fields:
        if field not in transaction or not str(transaction[field]).strip():
            return False, f"Missing or empty field: {field}"

    try:
        amount = Decimal(str(transaction["amount"]))

        if not amount.is_finite() or amount <= 0:
            return False, "Amount must be a positive number"

    except (InvalidOperation, ValueError):
        return False, "Invalid transaction amount"

    transaction_type = str(
        transaction["transaction_type"]
    ).strip().upper()

    if transaction_type not in VALID_TRANSACTION_TYPES:
        return False, "Invalid transaction type"

    try:
        datetime.fromisoformat(transaction["timestamp"])
    except (ValueError, TypeError):
        return False, "Invalid timestamp format"

    return True, "Transaction is valid"