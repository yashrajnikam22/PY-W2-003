from decimal import Decimal
from collections import Counter, defaultdict, deque

def count_transaction_types(transactions):
    return Counter(
        transaction["transaction_type"]
        for transaction in transactions
    )

def calculate_customer_totals(transactions):

    customer_totals = defaultdict(Decimal)
    for transaction in transactions:

        customer_id = transaction["customer_id"]
        amount = Decimal(transaction["amount"])
        customer_totals[customer_id] += amount

    return customer_totals

def get_recent_transactions(transactions, limit=5):

    recent = deque(maxlen=limit)
    for transaction in transactions:
        recent.append(transaction)

    return recent