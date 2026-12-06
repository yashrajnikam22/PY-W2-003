from collections import defaultdict
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal

class ReportGenerator:

    def __init__(self, transaction_manager, account_manager):
        self.transaction_manager = transaction_manager
        self.account_manager = account_manager

    @staticmethod
    def _normalize_datetime(value, end_date=False):
        """
        Convert date/datetime inputs into timezone-aware UTC datetimes.

        A date used as an end date includes the entire day.
        """
        if value is None:
            return None

        if isinstance(value, datetime):
            result = value

            if result.tzinfo is None:
                result = result.replace(tzinfo=timezone.utc)
            else:
                result = result.astimezone(timezone.utc)

            return result

        if isinstance(value, date):
            result = datetime.combine(
                value,
                time.min,
                tzinfo=timezone.utc
            )

            if end_date:
                result += timedelta(days=1)

            return result

        raise TypeError("Date filters must be date or datetime objects.")

    def _get_filtered_transactions(self, start_date=None, end_date=None):

        start = self._normalize_datetime(start_date)
        end = self._normalize_datetime(end_date, end_date=True)

        if start is not None and end is not None and start >= end:
            raise ValueError("Start date must be before end date.")

        transactions = self.transaction_manager.get_all_transactions()
        filtered = []

        for transaction in transactions:

            transaction_date = self._normalize_datetime(
                transaction.timestamp
            )

            if start is not None and transaction_date < start:
                continue

            if end is not None and transaction_date >= end:
                continue

            filtered.append(transaction)

        return sorted(
            filtered,
            key=lambda transaction: transaction.timestamp
        )

    def generate_transaction_summary(self, start_date=None, end_date=None):

        transactions = self._get_filtered_transactions(
            start_date,
            end_date
        )

        completed = [t for t in transactions if t.status == "COMPLETED"]
        failed = [t for t in transactions if t.status == "FAILED"]
        pending = [t for t in transactions if t.status == "PENDING"]

        transaction_types = {
            "DEPOSIT": Decimal("0"),
            "WITHDRAWAL": Decimal("0"),
            "TRANSFER": Decimal("0")
        }

        for transaction in completed:

            transaction_type = transaction.transaction_type.upper()

            if transaction_type in transaction_types:
                transaction_types[transaction_type] += transaction.amount

        total_volume = sum(
            (t.amount for t in completed),
            Decimal("0")
        )

        return {
            "total_transactions": len(transactions),
            "completed_transactions": len(completed),
            "failed_transactions": len(failed),
            "pending_transactions": len(pending),
            "total_volume": total_volume,
            "deposit_total": transaction_types["DEPOSIT"],
            "withdrawal_total": transaction_types["WITHDRAWAL"],
            "transfer_total": transaction_types["TRANSFER"]
        }

    def generate_account_statement(
        self,
        account_number,
        start_date=None,
        end_date=None):

        account = self.account_manager.get_account(account_number)

        if account is None:
            raise ValueError("Account not found.")

        transactions = self._get_filtered_transactions(
            start_date,
            end_date
        )

        statement = []
        total_credits = Decimal("0")
        total_debits = Decimal("0")

        for transaction in transactions:

            direction = None
            signed_amount = Decimal("0")

            if transaction.destination_account == account_number:
                direction = "CREDIT"
                signed_amount = transaction.amount

            elif transaction.source_account == account_number:
                direction = "DEBIT"
                signed_amount = -transaction.amount

            else:
                continue

            if transaction.status == "COMPLETED":

                if direction == "CREDIT":
                    total_credits += transaction.amount
                else:
                    total_debits += transaction.amount

            statement.append({
                "transaction_id": transaction.transaction_id,
                "date": transaction.timestamp,
                "transaction_type": transaction.transaction_type,
                "direction": direction,
                "amount": transaction.amount,
                "signed_amount": signed_amount,
                "status": transaction.status,
                "risk_level": transaction.risk_level
            })

        return {
            "account_number": account_number,
            "customer_id": account.customer_id,
            "current_balance": account.balance,
            "balance_description": "Current account balance (not period-end balance)",
            "total_credits": total_credits,
            "total_debits": total_debits,
            "transaction_count": len(statement),
            "transactions": statement
        }

    def generate_fraud_report(self, start_date=None, end_date=None):

        transactions = self._get_filtered_transactions(
            start_date,
            end_date
        )

        risk_distribution = {
            "LOW": 0,
            "MEDIUM": 0,
            "HIGH": 0,
            "CRITICAL": 0
        }

        suspicious_transactions = []
        failed_transactions = []

        for transaction in transactions:

            risk_level = transaction.risk_level

            if risk_level in risk_distribution:
                risk_distribution[risk_level] += 1

            # This matches the existing RiskAnalyzer suspicious threshold.
            if transaction.risk_score >= 30:
                suspicious_transactions.append({
                    "transaction_id": transaction.transaction_id,
                    "amount": transaction.amount,
                    "risk_score": transaction.risk_score,
                    "risk_level": transaction.risk_level,
                    "reasons": transaction.fraud_reasons
                })

            if transaction.status == "FAILED":
                failed_transactions.append({
                    "transaction_id": transaction.transaction_id,
                    "amount": transaction.amount,
                    "transaction_type": transaction.transaction_type,
                    "risk_level": transaction.risk_level,
                    "reasons": transaction.fraud_reasons
                })

        return {
            "total_transactions": len(transactions),
            "risk_distribution": risk_distribution,
            "suspicious_count": len(suspicious_transactions),
            "failed_count": len(failed_transactions),
            "suspicious_transactions": suspicious_transactions,
            "failed_transactions": failed_transactions
        }

    def generate_daily_summary(self, start_date=None, end_date=None):

        transactions = self._get_filtered_transactions(
            start_date,
            end_date
        )

        daily_data = {}

        for transaction in transactions:

            day = self._normalize_datetime(
                transaction.timestamp
            ).date().isoformat()

            if day not in daily_data:
                daily_data[day] = {
                    "date": day,
                    "total_transactions": 0,
                    "completed_transactions": 0,
                    "failed_transactions": 0,
                    "pending_transactions": 0,
                    "deposit_total": Decimal("0"),
                    "withdrawal_total": Decimal("0"),
                    "transfer_total": Decimal("0"),
                    "total_volume": Decimal("0")
                }

            daily = daily_data[day]
            daily["total_transactions"] += 1

            if transaction.status == "FAILED":
                daily["failed_transactions"] += 1

            elif transaction.status == "PENDING":
                daily["pending_transactions"] += 1

            elif transaction.status == "COMPLETED":

                daily["completed_transactions"] += 1

                amount = transaction.amount
                transaction_type = transaction.transaction_type.upper()

                if transaction_type == "DEPOSIT":
                    daily["deposit_total"] += amount

                elif transaction_type == "WITHDRAWAL":
                    daily["withdrawal_total"] += amount

                elif transaction_type == "TRANSFER":
                    daily["transfer_total"] += amount

                daily["total_volume"] += amount

        return sorted(
            daily_data.values(),
            key=lambda item: item["date"]
        )

    def generate_monthly_summary(self, start_date=None, end_date=None):

        daily_summary = self.generate_daily_summary(
            start_date,
            end_date
        )

        monthly_data = defaultdict(lambda: {
            "month": "",
            "total_transactions": 0,
            "completed_transactions": 0,
            "failed_transactions": 0,
            "pending_transactions": 0,
            "deposit_total": Decimal("0"),
            "withdrawal_total": Decimal("0"),
            "transfer_total": Decimal("0"),
            "total_volume": Decimal("0")
        })

        for daily in daily_summary:

            month = daily["date"][:7]
            monthly = monthly_data[month]
            monthly["month"] = month

            for key in (
                "total_transactions",
                "completed_transactions",
                "failed_transactions",
                "pending_transactions",
                "deposit_total",
                "withdrawal_total",
                "transfer_total",
                "total_volume"
            ):
                monthly[key] += daily[key]

        return [
            monthly_data[month]
            for month in sorted(monthly_data)
        ]

    def generate_dashboard_summary(self, start_date=None, end_date=None):

        transaction_summary = self.generate_transaction_summary(
            start_date,
            end_date
        )

        fraud_report = self.generate_fraud_report(
            start_date,
            end_date
        )

        total = transaction_summary["total_transactions"]
        completed = transaction_summary["completed_transactions"]

        success_rate = (
            round((completed / total) * 100, 2)
            if total else 0
        )

        return {
            **transaction_summary,
            "success_rate": success_rate,
            "suspicious_transactions": fraud_report["suspicious_count"],
            "high_risk_transactions": (
                fraud_report["risk_distribution"]["HIGH"]
                + fraud_report["risk_distribution"]["CRITICAL"]
            ),
            "risk_distribution": fraud_report["risk_distribution"]
        }
