import json
from pathlib import Path
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle
from reportlab.lib.units import inch

BASE_DIR = Path(__file__).resolve().parents[2]
REPORTS_DIR = BASE_DIR / "reports"

class ReportExporter:

    def __init__(self):
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    def _get_path(self, filename):
        path = Path(filename)

        if not path.is_absolute():
            path = REPORTS_DIR / path

        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def export_transaction_summary_csv(self, summary, filename="transaction_summary.csv"):

        path = self._get_path(filename)

        df = pd.DataFrame(
            list(summary.items()),
            columns=["Metric", "Value"]
        )

        df.to_csv(path, index=False)

        return str(path)

    def export_account_statement_csv(self, statement, filename="account_statement.csv"):

        path = self._get_path(filename)

        df = pd.DataFrame(statement["transactions"])

        df.to_csv(path, index=False)

        return str(path)

    def export_daily_summary_csv(self, daily_summary, filename="daily_summary.csv"):

        path = self._get_path(filename)

        df = pd.DataFrame(daily_summary)

        df.to_csv(path, index=False)

        return str(path)

    def export_fraud_report_csv(self, fraud_report, filename="fraud_report.csv"):

        path = self._get_path(filename)

        rows = []

        for transaction in fraud_report["suspicious_transactions"]:
            rows.append({
                "record_type": "SUSPICIOUS",
                **transaction
            })

        for transaction in fraud_report["failed_transactions"]:
            rows.append({
                "record_type": "FAILED",
                **transaction
            })

        df = pd.DataFrame(rows)

        df.to_csv(path, index=False)

        return str(path)

    def export_account_statement_pdf(self, statement, filename="account_statement.pdf"):

        path = self._get_path(filename)

        document = SimpleDocTemplate(
            str(path),
            pagesize=landscape(A4),
            rightMargin=15 * mm,
            leftMargin=15 * mm,
            topMargin=15 * mm,
            bottomMargin=15 * mm
        )

        styles = getSampleStyleSheet()
        elements = []

        elements.append(
            Paragraph("Financial Account Statement", styles["Title"])
        )

        elements.append(Spacer(1, 12))

        elements.append(
            Paragraph(
                f"Account Number: {statement['account_number']}",
                styles["Normal"]
            )
        )

        elements.append(
            Paragraph(
                f"Customer ID: {statement['customer_id']}",
                styles["Normal"]
            )
        )

        elements.append(
            Paragraph(
                f"Current Balance: {statement['current_balance']}",
                styles["Normal"]
            )
        )

        elements.append(
            Paragraph(
                f"Total Credits: {statement['total_credits']}",
                styles["Normal"]
            )
        )

        elements.append(
            Paragraph(
                f"Total Debits: {statement['total_debits']}",
                styles["Normal"]
            )
        )

        elements.append(Spacer(1, 18))

        table_data = [[
            "Transaction ID",
            "Date",
            "Type",
            "Direction",
            "Amount",
            "Status",
            "Risk"
        ]]

        for transaction in statement["transactions"]:
            table_data.append([
                transaction["transaction_id"],
                str(transaction["date"]),
                transaction["transaction_type"],
                transaction["direction"],
                str(transaction["amount"]),
                transaction["status"],
                transaction["risk_level"]
            ])

        if len(table_data) == 1:
            table_data.append(["No transactions found", "", "", "", "", "", ""])

        table = Table(
            table_data,
            repeatRows=1,
            colWidths=[55 * mm, 35 * mm, 25 * mm, 25 * mm, 25 * mm, 25 * mm, 20 * mm]
        )

        table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 6),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("FONTSIZE", (0, 0), (-1, -1), 8)
            ])
        )

        elements.append(table)
        document.build(elements)
        return str(path)

    def export_monthly_summary_csv(self, monthly_summary, filename="monthly_summary.csv"):
        """Export monthly financial summaries to CSV."""
        records = monthly_summary.get("monthly_summary", [])

        if isinstance(records, dict):
            records = list(records.values())

        dataframe = pd.DataFrame(records)

        if dataframe.empty:
            dataframe = pd.DataFrame(columns=[
                "month",
                "total_transactions",
                "completed_transactions",
                "failed_transactions",
                "pending_transactions",
                "deposit_total",
                "withdrawal_total",
                "transfer_total",
                "total_volume",
            ])

        output_path = self._get_path(filename)
        dataframe.to_csv(output_path, index=False)
        return output_path

    def export_dashboard_summary_csv(self, dashboard_summary, filename="dashboard_summary.csv"):
        """Export dashboard metrics to a simple metric/value CSV."""
        records = []

        for key, value in dashboard_summary.items():
            if isinstance(value, dict):
                for sub_key, sub_value in value.items():
                    records.append({
                        "metric": f"{key}_{sub_key}",
                        "value": str(sub_value)
                    })
            else:
                records.append({
                    "metric": key,
                    "value": str(value)
                })

        dataframe = pd.DataFrame(records, columns=["metric", "value"])
        output_path = self._get_path(filename)
        dataframe.to_csv(output_path, index=False)
        return output_path

    def export_dashboard_summary_pdf(
        self,
        dashboard_summary,
        filename="dashboard_summary.pdf"
    ):
        """Export dashboard metrics as a readable PDF."""
        output_path = self._get_path(filename)

        document = SimpleDocTemplate(
            str(output_path),
            pagesize=A4,
            rightMargin=40,
            leftMargin=40,
            topMargin=40,
            bottomMargin=40
        )

        styles = getSampleStyleSheet()
        elements = [
            Paragraph("Financial Dashboard Summary", styles["Title"]),
            Spacer(1, 20)
        ]

        rows = [["Metric", "Value"]]

        for key, value in dashboard_summary.items():
            if isinstance(value, dict):
                for sub_key, sub_value in value.items():
                    rows.append([
                        str(key.replace("_", " ").title()) +
                        " - " + str(sub_key),
                        str(sub_value)
                    ])
            else:
                rows.append([
                    str(key.replace("_", " ").title()),
                    str(value)
                ])

        table = Table(rows, repeatRows=1)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243B53")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 8),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))

        elements.append(table)
        document.build(elements)

        return output_path

    def _prepare_csv_value(self, value):
        """Convert complex values into readable CSV-friendly values."""
        if isinstance(value, (dict, list, tuple)):
            return json.dumps(value, default=str)
        return value

    def export_monthly_summary_csv(self, monthly_summary, filename="monthly_summary.csv"):
        """Export monthly financial summaries to CSV."""
        if isinstance(monthly_summary, list):
            records = monthly_summary
        else:
            records = (
                monthly_summary.get("months")
                or monthly_summary.get("monthly_summaries")
                or monthly_summary.get("monthly_data")
                or []
            )

        cleaned_records = [
            {
                key: self._prepare_csv_value(value)
                for key, value in record.items()
            }
            for record in records
        ]

        df = pd.DataFrame(cleaned_records)

        if df.empty:
            df = pd.DataFrame(columns=[
                "month",
                "total_transactions",
                "completed_transactions",
                "failed_transactions",
                "deposit_total",
                "withdrawal_total",
                "transfer_total",
                "total_volume",
            ])

        file_path = self._get_path(filename)
        df.to_csv(file_path, index=False)
        return file_path

    def export_dashboard_summary_csv(
        self,
        dashboard_summary,
        filename="dashboard_summary.csv"
    ):
        """Export dashboard metrics to a two-column CSV."""
        rows = []

        def flatten_metrics(data, prefix=""):
            for key, value in data.items():
                metric_name = f"{prefix}{key}"

                if isinstance(value, dict):
                    flatten_metrics(value, f"{metric_name}.")
                elif isinstance(value, (list, tuple)):
                    rows.append({
                        "metric": metric_name,
                        "value": self._prepare_csv_value(value)
                    })
                else:
                    rows.append({
                        "metric": metric_name,
                        "value": self._prepare_csv_value(value)
                    })

        flatten_metrics(dashboard_summary)

        df = pd.DataFrame(rows, columns=["metric", "value"])
        file_path = self._get_path(filename)
        df.to_csv(file_path, index=False)

        return file_path

    def export_dashboard_summary_pdf(
        self,
        dashboard_summary,
        filename="dashboard_summary.pdf"
    ):
        """Generate a PDF dashboard report."""
        file_path = self._get_path(filename)

        document = SimpleDocTemplate(
            str(file_path),
            pagesize=landscape(A4),
            rightMargin=35,
            leftMargin=35,
            topMargin=35,
            bottomMargin=35,
        )

        styles = getSampleStyleSheet()
        elements = []

        elements.append(
            Paragraph("Financial System Dashboard", styles["Title"])
        )
        elements.append(Spacer(1, 0.2 * inch))

        elements.append(
            Paragraph(
                "Financial performance and fraud monitoring overview",
                styles["Normal"]
            )
        )
        elements.append(Spacer(1, 0.3 * inch))

        table_data = [["Metric", "Value"]]

        def flatten_metrics(data, prefix=""):
            for key, value in data.items():
                metric_name = f"{prefix}{key}"

                if isinstance(value, dict):
                    flatten_metrics(value, f"{metric_name}.")
                elif isinstance(value, (list, tuple)):
                    table_data.append([
                        metric_name,
                        json.dumps(value, default=str)
                    ])
                else:
                    table_data.append([
                        metric_name,
                        str(value)
                    ])

        flatten_metrics(dashboard_summary)

        report_table = Table(
            table_data,
            colWidths=[3.5 * inch, 5.5 * inch],
            repeatRows=1,
        )

        report_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243B53")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                colors.white,
                colors.HexColor("#F1F5F9")
            ]),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ]))

        elements.append(report_table)
        document.build(elements)

        return file_path
