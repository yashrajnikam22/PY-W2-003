from datetime import datetime, timezone, timedelta

from app.transactions.transaction import (
    DepositTransaction,
    WithdrawalTransaction
)

from app.fraud_detection.fraud_detector import FraudDetector


detector = FraudDetector()

# Rule 1: Large transaction
normal = DepositTransaction(5000, "ACC001")
large = DepositTransaction(15000, "ACC001")

print("--- Large Transaction Test ---")
print("Normal:", detector.check_large_transaction(normal))
print("Large:", detector.check_large_transaction(large))


# Rule 2: Transaction velocity
current = DepositTransaction(500, "ACC001")
current.timestamp = datetime.now(timezone.utc)

history = []

for i in range(5):
    old_transaction = DepositTransaction(500, "ACC001")
    old_transaction.timestamp = current.timestamp - timedelta(minutes=i + 1)
    history.append(old_transaction)

print("\n--- Transaction Velocity Test ---")
print(
    "Suspicious:",
    detector.check_transaction_velocity(current, history)
)


# Rule 3: Repeated failures
failed_history = []

for i in range(4):
    failed = WithdrawalTransaction(500, "ACC001")
    failed.status = "FAILED"
    failed_history.append(failed)

print("\n--- Repeated Failure Test ---")
print(
    "Suspicious:",
    detector.check_repeated_failures("ACC001", failed_history)
)