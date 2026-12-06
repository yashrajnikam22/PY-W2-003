
from datetime import datetime, timezone, date
from decimal import Decimal
from types import SimpleNamespace

import pytest

from app.reporting.report_generator import ReportGenerator


@pytest.fixture
def report_generator():

    customer = SimpleNamespace(
        customer_id="CUST001",
        balance=Decimal("5000.00")
    )

    account_manager = SimpleNamespace(
        get_account=lambda account_number: (
            customer if account_number == "ACC001" else None
        )
    )

    transactions = [
        SimpleNamespace(
            transaction_id="TXN001",
            amount=Decimal("1000.00"),
            transaction_type="DEPOSIT",
            source_account=None,
            destination_account="ACC001",
            timestamp=datetime(2026, 12, 1, 10, tzinfo=timezone.utc),
            status="COMPLETED",
            risk_score=10,
            risk_level="LOW",
            fraud_reasons=[]
        ),
        SimpleNamespace(
            transaction_id="TXN002",
            amount=Decimal("300.00"),
            transaction_type="WITHDRAWAL",
            source_account="ACC001",
            destination_account=None,
            timestamp=datetime(2026, 12, 2, 11, tzinfo=timezone.utc),
            status="COMPLETED",
            risk_score=60,
            risk_level="HIGH",
            fraud_reasons=["Large transaction"]
        ),
        SimpleNamespace(
            transaction_id="TXN003",
            amount=Decimal("200.00"),
            transaction_type="TRANSFER",
            source_account="ACC001",
            destination_account="ACC002",
            timestamp=datetime(2026, 12, 3, 12, tzinfo=timezone.utc),
            status="FAILED",
            risk_score=80,
            risk_level="CRITICAL",
            fraud_reasons=["Suspicious activity"]
        )
    ]

    transaction_manager = SimpleNamespace(
        get_all_transactions=lambda: transactions
    )

    return ReportGenerator(
        transaction_manager,
        account_manager
    )


def test_transaction_summary(report_generator):

    result = report_generator.generate_transaction_summary()

    assert result["total_transactions"] == 3
    assert result["completed_transactions"] == 2
    assert result["failed_transactions"] == 1
    assert result["deposit_total"] == Decimal("1000.00")
    assert result["withdrawal_total"] == Decimal("300.00")
    assert result["total_volume"] == Decimal("1300.00")


def test_account_statement(report_generator):

    result = report_generator.generate_account_statement("ACC001")

    assert result["transaction_count"] == 3
    assert result["total_credits"] == Decimal("1000.00")
    assert result["total_debits"] == Decimal("300.00")
    assert result["current_balance"] == Decimal("5000.00")


def test_fraud_report(report_generator):

    result = report_generator.generate_fraud_report()

    assert result["suspicious_count"] == 2
    assert result["failed_count"] == 1
    assert result["risk_distribution"]["HIGH"] == 1
    assert result["risk_distribution"]["CRITICAL"] == 1


def test_daily_summary(report_generator):

    result = report_generator.generate_daily_summary()

    assert len(result) == 3
    assert result[0]["date"] == "2026-12-01"
    assert result[0]["deposit_total"] == Decimal("1000.00")


def test_monthly_summary(report_generator):

    result = report_generator.generate_monthly_summary()

    assert len(result) == 1
    assert result[0]["month"] == "2026-12"
    assert result[0]["total_transactions"] == 3


def test_dashboard_summary(report_generator):

    result = report_generator.generate_dashboard_summary()

    assert result["total_transactions"] == 3
    assert result["success_rate"] == pytest.approx(66.67)
    assert result["suspicious_transactions"] == 2
    assert result["high_risk_transactions"] == 2


def test_date_filter(report_generator):

    result = report_generator.generate_transaction_summary(
        start_date=date(2026, 12, 2),
        end_date=date(2026, 12, 2)
    )

    assert result["total_transactions"] == 1
    assert result["withdrawal_total"] == Decimal("300.00")


def test_invalid_date_range(report_generator):

    with pytest.raises(ValueError):
        report_generator.generate_transaction_summary(
            start_date=date(2026, 12, 3),
            end_date=date(2026, 12, 1)
        )


def test_unknown_account(report_generator):

    with pytest.raises(ValueError, match="Account not found"):
        report_generator.generate_account_statement("UNKNOWN")
