class FinancialReportService:

    def __init__(self, report_generator, report_exporter):
        self.report_generator = report_generator
        self.report_exporter = report_exporter

    def export_transaction_summary(self):
        summary = self.report_generator.generate_transaction_summary()
        path = self.report_exporter.export_transaction_summary_csv(summary)
        return path

    def export_account_statement(self, account_number):
        statement = self.report_generator.generate_account_statement(
            account_number
        )

        csv_path = self.report_exporter.export_account_statement_csv(statement)
        pdf_path = self.report_exporter.export_account_statement_pdf(statement)

        return {
            "csv": csv_path,
            "pdf": pdf_path
        }

    def export_daily_summary(self):
        summary = self.report_generator.generate_daily_summary()
        return self.report_exporter.export_daily_summary_csv(summary)

    def export_monthly_summary(self):
        summary = self.report_generator.generate_monthly_summary()
        return self.report_exporter.export_monthly_summary_csv(summary)

    def export_fraud_report(self):
        report = self.report_generator.generate_fraud_report()
        return self.report_exporter.export_fraud_report_csv(report)

    def export_dashboard(self):
        summary = self.report_generator.generate_dashboard_summary()

        csv_path = self.report_exporter.export_dashboard_summary_csv(summary)
        pdf_path = self.report_exporter.export_dashboard_summary_pdf(summary)

        return {
            "csv": csv_path,
            "pdf": pdf_path
        }

    def export_all_reports(self, account_number=None):
        """Generate all available reports."""
        generated_reports = {}

        generated_reports["transaction_summary"] = (
            self.export_transaction_summary()
        )

        generated_reports["daily_summary"] = self.export_daily_summary()

        generated_reports["monthly_summary"] = (
            self.export_monthly_summary()
        )

        generated_reports["fraud_report"] = self.export_fraud_report()

        generated_reports["dashboard"] = self.export_dashboard()

        if account_number is not None:
            generated_reports["account_statement"] = (
                self.export_account_statement(account_number)
            )

        return generated_reports
