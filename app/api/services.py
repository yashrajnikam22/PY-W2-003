from app.customers.customer_manager import CustomerManager
from app.accounts.account_manager import AccountManager
from app.transactions.transaction_manager import TransactionManager
from app.transactions.transaction_executor import TransactionExecutor
from app.reporting.report_generator import ReportGenerator
from database.repositories.customer_repository import CustomerRepository
from database.repositories.account_repository import AccountRepository
from database.repositories.transaction_repository import TransactionRepository

def create_services():

    customer_repository = CustomerRepository()
    account_repository = AccountRepository()
    transaction_repository = TransactionRepository()

    customer_manager = CustomerManager(customer_repository)

    account_manager = AccountManager(customer_manager,account_repository)

    transaction_manager = TransactionManager(transaction_repository)

    transaction_executor = TransactionExecutor(account_manager,transaction_manager)

    report_generator = ReportGenerator(transaction_manager,account_manager)

    return {
        "customer_manager": customer_manager,
        "account_manager": account_manager,
        "transaction_manager": transaction_manager,
        "transaction_executor": transaction_executor,
        "report_generator": report_generator
    }
