from app.ingestion.validator import validate_transaction
from app.ingestion.normalizer import normalize_transaction

def process_transactions(transactions):
    valid_transactions = []
    rejected_transactions = []

    for transaction in transactions:

        is_valid, message = validate_transaction(transaction)

        if is_valid:
            normalized = normalize_transaction(transaction)
            valid_transactions.append(normalized)

        else:
            rejected_transactions.append({"transaction": transaction,"reason": message})

    summary = {
        "total": len(transactions),
        "valid": len(valid_transactions),
        "rejected": len(rejected_transactions)
    }

    return valid_transactions, rejected_transactions, summary