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

executor.execute_deposit(transaction)

print("Transaction Status:", transaction.status)
print("Updated Balance:", account.balance)
print("Stored Transactions:", len(transaction_manager.get_all_transactions()))

print("\n--- Withdrawal Test ---")

withdrawal = WithdrawalTransaction(3000, "ACC001")

executor.execute_withdrawal(withdrawal)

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

executor.execute_transfer(transfer)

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