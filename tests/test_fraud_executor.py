
from types import SimpleNamespace
from decimal import Decimal

import pytest

from app.transactions.transaction_executor import TransactionExecutor


class FakeRiskAnalyzer:

    def __init__(self, risk_level, risk_score):
        self.risk_level = risk_level
        self.risk_score = risk_score

    def analyze_transaction(self, transaction, history):
        return {
            "risk_score": self.risk_score,
            "risk_level": self.risk_level,
            "is_suspicious": True,
            "reasons": ["Simulated fraud risk"]
        }


class FakeTransactionManager:

    def __init__(self):
        self.transactions = {}
        self.transaction_repository = None

    def get_all_transactions(self):
        return []


@pytest.mark.parametrize(
    "risk_level, risk_score",
    [
        ("HIGH", 60),
        ("CRITICAL", 90),
    ]
)
def test_executor_blocks_high_risk_transactions(risk_level, risk_score):

    transaction_manager = FakeTransactionManager()

    account_manager = SimpleNamespace(
        account_repository=None
    )

    executor = TransactionExecutor(
        account_manager,
        transaction_manager
    )

    executor.risk_analyzer = FakeRiskAnalyzer(
        risk_level,
        risk_score
    )

    transaction = SimpleNamespace(
        transaction_id="TEST_FRAUD_001",
        amount=Decimal("500.00"),
        transaction_type="TRANSFER",
        source_account="ACC001",
        destination_account="ACC019AFAE1",
        status="PENDING",
        risk_score=0,
        risk_level="LOW",
        fraud_reasons=[]
    )

    with pytest.raises(ValueError, match="Transaction blocked"):
        executor.execute_transfer(transaction)

    assert transaction.status == "FAILED"
    assert transaction.risk_level == risk_level
    assert transaction.transaction_id in transaction_manager.transactions
