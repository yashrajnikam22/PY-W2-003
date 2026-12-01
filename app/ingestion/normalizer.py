from decimal import Decimal
from datetime import datetime

def normalize_transaction(transaction):
    normalized = transaction.copy()

    normalized["transaction_id"] = str(
        normalized["transaction_id"]
    ).strip()

    normalized["customer_id"] = str(
        normalized["customer_id"]
    ).strip()

    normalized["amount"] = Decimal(
        str(normalized["amount"])
    )

    normalized["transaction_type"] = str(
        normalized["transaction_type"]
    ).strip().upper()

    normalized["timestamp"] = datetime.fromisoformat(
        normalized["timestamp"]
    )

    return normalized