
from pathlib import Path
from types import SimpleNamespace

from app.reporting.report_service import FinancialReportService


class FakeReportGenerator:

    def generate_transaction_summary(self):
        return {"total_transactions": 10}

    def generate_account_statement(self, account_number):
        return {
            "account_number": account_number,
            "transactions": []
        }

    def generate_daily_summary(self):
        return {"days": []}

    def generate_monthly_summary(self):
        return {"months": []}

    def generate_fraud_report(self):
        return {
            "suspicious_transactions": [],
            "failed_transactions": []
        }

    def generate_dashboard_summary(self):
        return {"total_transactions": 10}


class FakeReportExporter:

    def _fake_path(self, filename):
        return Path("reports") / filename

    def export_transaction_summary_csv(self, summary):
        return self._fake_path("transaction_summary.csv")

    def export_account_statement_csv(self, statement):
        return self._fake_path("account_statement.csv")

    def export_account_statement_pdf(self, statement):
        return self._fake_path("account_statement.pdf")

    def export_daily_summary_csv(self, summary):
        return self._fake_path("daily_summary.csv")

    def export_monthly_summary_csv(self, summary):
        return self._fake_path("monthly_summary.csv")

    def export_fraud_report_csv(self, report):
        return self._fake_path("fraud_report.csv")

    def export_dashboard_summary_csv(self, summary):
        return self._fake_path("dashboard_summary.csv")

    def export_dashboard_summary_pdf(self, summary):
        return self._fake_path("dashboard_summary.pdf")


def test_export_all_reports():
    service = FinancialReportService(
        FakeReportGenerator(),
        FakeReportExporter()
    )

    result = service.export_all_reports("ACC001")

    assert "transaction_summary" in result
    assert "daily_summary" in result
    assert "monthly_summary" in result
    assert "fraud_report" in result
    assert "dashboard" in result
    assert "account_statement" in result

    assert result["dashboard"]["csv"].name == "dashboard_summary.csv"
    assert result["account_statement"]["pdf"].name == "account_statement.pdf"


def test_export_all_reports_without_account():
    service = FinancialReportService(
        FakeReportGenerator(),
        FakeReportExporter()
    )

    result = service.export_all_reports()

    assert "dashboard" in result
    assert "account_statement" not in result
