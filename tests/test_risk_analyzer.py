from app.transactions.transaction import DepositTransaction
from app.fraud_detection.risk_analyzer import RiskAnalyzer


analyzer = RiskAnalyzer()

# Normal transaction
normal = DepositTransaction(5000, "ACC001")

# Large transaction
large = DepositTransaction(15000, "ACC001")

# Analyze transactions
normal_result = analyzer.analyze_transaction(normal, [])
large_result = analyzer.analyze_transaction(large, [])

print("--- Normal Transaction ---")
print(normal_result)

print("\n--- Large Transaction ---")
print(large_result)