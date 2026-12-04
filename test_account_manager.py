from datetime import datetime, timezone, timedelta
from app.accounts.account import Account
from app.accounts.account_manager import AccountManager
from app.transactions.transaction import DepositTransaction
from app.transactions.transaction_manager import TransactionManager
from app.transactions.transaction_executor import TransactionExecutor
from app.customers.customer_manager import CustomerManager
from app.transactions.transaction import WithdrawalTransaction
from app.transactions.transaction import TransferTransaction


customer_manager = CustomerManager()
account_manager = AccountManager(customer_manager)
transaction_manager = TransactionManager()

account = Account("ACC001", "C001", 10000)
account_manager.accounts[account.account_number] = account

executor = TransactionExecutor(
    account_manager,
    transaction_manager
)

transaction = DepositTransaction(2000, "ACC001")

# executor.execute_deposit(transaction)

print("Transaction Status:", transaction.status)
print("Updated Balance:", account.balance)
print("Stored Transactions:", len(transaction_manager.get_all_transactions()))

print("\n--- Withdrawal Test ---")

withdrawal = WithdrawalTransaction(3000, "ACC001")

# executor.execute_withdrawal(withdrawal)

print("Transaction Status:", withdrawal.status)
print("Updated Balance:", account.balance)
print("Stored Transactions:", len(transaction_manager.get_all_transactions()))

print("\n--- Transfer Test ---")

destination_account = Account("ACC002", "C002", 5000)

account_manager.accounts[destination_account.account_number] = destination_account

transfer = TransferTransaction(
    2000,
    "ACC001",
    "ACC002"
)

# executor.execute_transfer(transfer)

print("Transaction Status:", transfer.status)
print("Source Balance:", account.balance)
print("Destination Balance:", destination_account.balance)
print("Stored Transactions:", len(transaction_manager.get_all_transactions()))

print("\n--- Insufficient Balance Test ---")

failed_transfer = TransferTransaction(
    10000,
    "ACC001",
    "ACC002"
)

try:
    executor.execute_transfer(failed_transfer)

except ValueError as error:
    print("Error:", error)

print("Transaction Status:", failed_transfer.status)
print("Source Balance:", account.balance)
print("Destination Balance:", destination_account.balance)
print("Stored Transactions:", len(transaction_manager.get_all_transactions()))

print("\n--- Failed Transfer Status Test ---")

failed_transfer = TransferTransaction(
    10000,
    "ACC001",
    "ACC002"
)

try:
    executor.execute_transfer(failed_transfer)

except ValueError as error:
    print("Error:", error)

print("Transaction Status:", failed_transfer.status)
print("Source Balance:", account.balance)
print("Destination Balance:", destination_account.balance)
print("Stored Transactions:", len(transaction_manager.get_all_transactions()))

print("\n--- Transfer Rollback Test ---")

# Save current balances
source_before = account.balance
destination_before = destination_account.balance

# Temporarily replace destination deposit with a failing operation
original_deposit = destination_account.deposit

def failing_deposit(amount):
    raise ValueError("Simulated destination deposit failure.")

destination_account.deposit = failing_deposit

rollback_transfer = TransferTransaction(
    2000,
    "ACC001",
    "ACC002"
)

try:
    executor.execute_transfer(rollback_transfer)

except ValueError as error:
    print("Error:", error)

finally:
    # Restore original deposit method
    destination_account.deposit = original_deposit

print("Transaction Status:", rollback_transfer.status)
print("Source Balance Before:", source_before)
print("Source Balance After:", account.balance)
print("Destination Balance Before:", destination_before)
print("Destination Balance After:", destination_account.balance)

print("\n--- Account Transaction History ---")

history = transaction_manager.get_account_transactions("ACC001")

for transaction in history:
    print(
        transaction.transaction_type,
        transaction.amount,
        transaction.status
    )

print("Total Transactions:", len(history))

print("\n--- Duplicate Execution Test ---")

try:
    executor.execute_deposit(transaction)

except ValueError as error:
    print("Error:", error)

print("Transaction Status:", transaction.status)
print("Account Balance:", account.balance)
print("Stored Transactions:", len(transaction_manager.get_all_transactions()))

print("\n--- Fraud Detection Integration Test ---")

fraud_transaction = DepositTransaction(15000, "ACC001")

executor.execute_deposit(fraud_transaction)

print("Transaction Status:", fraud_transaction.status)
print("Risk Score:", fraud_transaction.risk_score)
print("Risk Level:", fraud_transaction.risk_level)
print("Fraud Reasons:", fraud_transaction.fraud_reasons)
print("Updated Balance:", account.balance)

print("\n--- Automatic Fraud Blocking Test ---")

# Create five recent transactions for ACC001
for i in range(5):
    old_transaction = DepositTransaction(500, "ACC001")

    old_transaction.timestamp = (
        datetime.now(timezone.utc) - timedelta(minutes=i + 1)
    )

    old_transaction.status = "COMPLETED"
    transaction_manager.add_transaction(old_transaction)


# Create a transaction that triggers both fraud rules
blocked_transaction = DepositTransaction(15000, "ACC001")

balance_before = account.balance

try:
    executor.execute_deposit(blocked_transaction)

except ValueError as error:
    print("Error:", error)

print("Transaction Status:", blocked_transaction.status)
print("Risk Score:", blocked_transaction.risk_score)
print("Risk Level:", blocked_transaction.risk_level)
print("Balance Before:", balance_before)
print("Balance After:", account.balance)