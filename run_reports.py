from pathlib import Path
from database.repositories.customer_repository import CustomerRepository
from database.repositories.account_repository import AccountRepository
from database.repositories.transaction_repository import TransactionRepository

from app.customers.customer_manager import CustomerManager
from app.accounts.account_manager import AccountManager
from app.transactions.transaction_manager import TransactionManager

from app.reporting.report_generator import ReportGenerator
from app.reporting.report_exporter import ReportExporter
from app.reporting.report_service import FinancialReportService


def main():
    print("Connecting to PostgreSQL and preparing reports...")

    # 1. Initialize repositories
    customer_repository = CustomerRepository()
    account_repository = AccountRepository()
    transaction_repository = TransactionRepository()

    # 2. Initialize database-backed managers
    customer_manager = CustomerManager(customer_repository)

    account_manager = AccountManager(
        customer_manager,
        account_repository
    )

    transaction_manager = TransactionManager(
        transaction_repository
    )

    # 3. Initialize reporting components
    report_generator = ReportGenerator(
        transaction_manager,
        account_manager
    )

    report_exporter = ReportExporter()

    report_service = FinancialReportService(
        report_generator,
        report_exporter
    )

    # 4. Generate all reports, including ACC001 statement
    generated_reports = report_service.export_all_reports(
        account_number="ACC001"
    )

    # 5. Display generated report paths
    print("\nReports generated:")

    for report_name, result in generated_reports.items():
        if isinstance(result, dict):
            for file_type, file_path in result.items():
                print(f"{report_name} ({file_type}): {file_path}")
        else:
            print(f"{report_name}: {result}")

    # 6. Verify generated files
    print("\nFile verification:")

    for report_name, result in generated_reports.items():
        paths = result.values() if isinstance(result, dict) else [result]

        for file_path in paths:
            exists = Path(file_path).exists()

            print(
            f"{Path(file_path).name}: "
            f"{'SUCCESS' if exists else 'FAILED'}"
            )

    print("\nReport generation process completed.")


if __name__ == "__main__":
    main()
