
from app.reporting.report_generator import ReportGenerator

from app.accounts.account_manager import AccountManager
from app.transactions.transaction_manager import TransactionManager

from database.repositories.account_repository import AccountRepository
from database.repositories.customer_repository import CustomerRepository
from database.repositories.transaction_repository import TransactionRepository

from app.customers.customer_manager import CustomerManager


def test_report_generator():

    customer_manager = CustomerManager(CustomerRepository())

    account_manager = AccountManager(
        customer_manager,
        AccountRepository()
    )

    transaction_manager = TransactionManager(
        TransactionRepository()
    )

    report_generator = ReportGenerator(
        transaction_manager,
        account_manager
    )

    # Test transaction summary.
    summary = report_generator.generate_transaction_summary()

    assert "total_transactions" in summary
    assert "total_volume" in summary
    assert "deposit_total" in summary
    assert "withdrawal_total" in summary
    assert "transfer_total" in summary

    print("\nTRANSACTION SUMMARY")
    print("-------------------")

    for key, value in summary.items():
        print(f"{key}: {value}")

    # Test fraud report.
    fraud_report = report_generator.generate_fraud_report()

    assert "risk_distribution" in fraud_report
    assert "suspicious_transactions" in fraud_report
    assert "failed_transactions" in fraud_report

    print("\nFRAUD REPORT")
    print("------------")
    print("Risk distribution:", fraud_report["risk_distribution"])
    print("Suspicious transactions:", fraud_report["suspicious_count"])
    print("Failed transactions:", fraud_report["failed_count"])

    print("\nReporting tests passed!")


if __name__ == "__main__":
    test_report_generator()
