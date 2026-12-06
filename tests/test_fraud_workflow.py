
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from types import SimpleNamespace

from app.fraud_detection.risk_analyzer import RiskAnalyzer


def make_transaction(
    transaction_id,
    amount,
    timestamp,
    source="ACC001",
    destination="ACC019AFAE1",
    status="COMPLETED"
):
    return SimpleNamespace(
        transaction_id=transaction_id,
        amount=Decimal(str(amount)),
        timestamp=timestamp,
        source_account=source,
        destination_account=destination,
        transaction_type="TRANSFER",
        status=status,
    )


def test_high_risk_transaction_detection():
    analyzer = RiskAnalyzer()
    now = datetime.now(timezone.utc)

    # Five recent transactions plus the current transaction
    history = [
        make_transaction(
            f"TXN{i}",
            100,
            now - timedelta(minutes=i),
        )
        for i in range(1, 6)
    ]

    current = make_transaction(
        "TXN_HIGH",
        15000,
        now,
        status="PENDING"
    )

    result = analyzer.analyze_transaction(current, history)

    assert result["risk_score"] >= 50
    assert result["risk_level"] in ("HIGH", "CRITICAL")
    assert result["is_suspicious"] is True


def test_critical_risk_transaction_detection():
    analyzer = RiskAnalyzer()
    now = datetime.now(timezone.utc)

    # Five recent transactions trigger velocity risk
    history = [
        make_transaction(
            f"TXN_RECENT_{i}",
            100,
            now - timedelta(minutes=i),
        )
        for i in range(1, 6)
    ]

    # Four older failed transactions trigger repeated-failure risk
    history.extend([
        make_transaction(
            f"TXN_FAILED_{i}",
            100,
            now - timedelta(minutes=30 + i),
            status="FAILED"
        )
        for i in range(1, 5)
    ])

    current = make_transaction(
        "TXN_CRITICAL",
        15000,
        now,
        status="PENDING"
    )

    result = analyzer.analyze_transaction(current, history)

    assert result["risk_score"] >= 80
    assert result["risk_level"] == "CRITICAL"
    assert result["is_suspicious"] is True
