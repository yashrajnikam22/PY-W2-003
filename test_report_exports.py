
from app.reporting.report_generator import ReportGenerator
from app.reporting.report_exporter import ReportExporter

from app.customers.customer_manager import CustomerManager
from app.accounts.account_manager import AccountManager
from app.transactions.transaction_manager import TransactionManager

from database.repositories.customer_repository import CustomerRepository
from database.repositories.account_repository import AccountRepository
from database.repositories.transaction_repository import TransactionRepository


def test_report_exports():

    customer_manager = CustomerManager(CustomerRepository())

    account_manager = AccountManager(
        customer_manager,
        AccountRepository()
    )

    transaction_manager = TransactionManager(
        TransactionRepository()
    )

    generator = ReportGenerator(
        transaction_manager,
        account_manager
    )

    exporter = ReportExporter()

    # Generate reports.
    summary = generator.generate_transaction_summary()
    daily_summary = generator.generate_daily_summary()
    fraud_report = generator.generate_fraud_report()

    # Export CSV files.
    summary_path = exporter.export_transaction_summary_csv(summary)
    daily_path = exporter.export_daily_summary_csv(daily_summary)
    fraud_path = exporter.export_fraud_report_csv(fraud_report)

    print("\nCSV EXPORTS")
    print("Summary:", summary_path)
    print("Daily analytics:", daily_path)
    print("Fraud report:", fraud_path)

    # Find an account with transaction history.
    transactions = transaction_manager.get_all_transactions()

    account_number = None

    for transaction in transactions:
        account_number = (
            transaction.destination_account
            or transaction.source_account
        )

        if account_number:
            break

    if account_number:
        statement = generator.generate_account_statement(account_number)

        csv_path = exporter.export_account_statement_csv(statement)
        pdf_path = exporter.export_account_statement_pdf(statement)

        print("\nACCOUNT STATEMENT EXPORTS")
        print("Account:", account_number)
        print("CSV:", csv_path)
        print("PDF:", pdf_path)
    else:
        print("\nNo transaction history available for account statement export.")

    print("\nAll report export tests passed!")


if __name__ == "__main__":
    test_report_exports()
