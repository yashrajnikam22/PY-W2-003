from app.fraud_detection.fraud_detector import FraudDetector

class RiskAnalyzer:

    def __init__(self):
        self.detector = FraudDetector()

    def analyze_transaction(self, transaction, transaction_history):

        risk_score = 0
        reasons = []

        if self.detector.check_large_transaction(transaction):
            risk_score += 30
            reasons.append("Large transaction detected")

        if self.detector.check_transaction_velocity(
            transaction, transaction_history
        ):
            risk_score += 40
            reasons.append("High transaction velocity detected")

        account_numbers = {
            account for account in (
                transaction.source_account,
                transaction.destination_account
            ) if account is not None
        }

        if any(
            self.detector.check_repeated_failures(
                account, transaction_history
            )
            for account in account_numbers
        ):
            risk_score += 30
            reasons.append("Repeated failed transactions detected")

        if risk_score >= 80:
            risk_level = "CRITICAL"
        elif risk_score >= 50:
            risk_level = "HIGH"
        elif risk_score >= 30:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"

        return {
            "transaction_id": transaction.transaction_id,
            "risk_score": risk_score,
            "risk_level": risk_level,
            "is_suspicious": risk_score >= 30,
            "reasons": reasons
        }