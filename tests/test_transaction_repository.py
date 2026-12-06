
from app.transactions.transaction import DepositTransaction
from database.repositories.transaction_repository import TransactionRepository


repository = TransactionRepository()

# ACC001 was created in our previous test.
transaction = DepositTransaction(
    250,
    "ACC001"
)

# 1. Insert transaction
print("Adding transaction...")

result = repository.add_transaction(transaction)

print("Inserted transaction ID:", result)

# 2. Retrieve transaction
print("\nRetrieving transaction...")

print(repository.get_transaction(transaction.transaction_id))

# 3. Retrieve all transactions
print("\nAll transactions...")

print(repository.get_all_transactions())

# 4. Retrieve account transaction history
print("\nAccount transaction history...")

print(repository.get_account_transactions("ACC001"))

# 5. Update transaction status
transaction.status = "COMPLETED"
transaction.risk_score = 0
transaction.risk_level = "LOW"
transaction.fraud_reasons = []

print("\nUpdating transaction...")

print(repository.update_transaction(transaction))

# 6. Verify updated transaction
print("\nUpdated transaction...")

print(repository.get_transaction(transaction.transaction_id))
