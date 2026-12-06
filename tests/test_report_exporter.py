
from pathlib import Path

from app.reporting.report_exporter import ReportExporter


def test_monthly_summary_csv():
    exporter = ReportExporter()

    summary = {
        "months": [
            {
                "month": "2026-12",
                "total_transactions": 10,
                "completed_transactions": 8,
                "failed_transactions": 2,
                "deposit_total": 5000,
                "withdrawal_total": 2000,
                "transfer_total": 1000,
                "total_volume": 8000,
            }
        ]
    }

    path = exporter.export_monthly_summary_csv(summary)

    assert Path(path).exists()
    assert Path(path).stat().st_size > 0


def test_dashboard_summary_csv():
    exporter = ReportExporter()

    summary = {
        "total_transactions": 10,
        "completed_transactions": 8,
        "success_rate": 80.0,
        "risk_distribution": {
            "LOW": 5,
            "MEDIUM": 2,
            "HIGH": 2,
            "CRITICAL": 1,
        },
    }

    path = exporter.export_dashboard_summary_csv(summary)

    assert Path(path).exists()
    assert Path(path).stat().st_size > 0


def test_dashboard_summary_pdf():
    exporter = ReportExporter()

    summary = {
        "total_transactions": 10,
        "completed_transactions": 8,
        "failed_transactions": 2,
        "success_rate": 80.0,
        "suspicious_count": 3,
    }

    path = exporter.export_dashboard_summary_pdf(summary)

    assert Path(path).exists()
    assert Path(path).stat().st_size > 0
