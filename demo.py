from decimal import Decimal, InvalidOperation
from datetime import datetime
from app.api.services import create_services
from database.connection import get_connection
from app.transactions.transaction import DepositTransaction,WithdrawalTransaction,TransferTransaction

WIDTH = 68
def line():
    print("=" * WIDTH)

def heading(title):
    print()
    line()
    print(title.center(WIDTH))
    line()

def pause():
    input("\nPress Enter to continue...")

def money(value):
    try:
        return f"Rs. {Decimal(str(value)):,.2f}"
    except Exception:
        return str(value)

def read_amount():
    try:
        amount = Decimal(input("Enter amount: ").strip())

        if not amount.is_finite() or amount <= 0:
            print("Enter a valid positive amount.")
            return None

        if amount.as_tuple().exponent < -2:
            print("Maximum two decimal places are allowed.")
            return None

        return amount

    except InvalidOperation:
        print("Invalid amount.")
        return None

def display_transaction(transaction):
    print("\nTransaction Result")
    print("-" * WIDTH)
    print("Transaction ID :", getattr(transaction, "transaction_id", "N/A"))
    print("Type            :", getattr(transaction, "transaction_type", "N/A"))
    print("Amount          :", money(getattr(transaction, "amount", 0)))
    print("Status          :", getattr(transaction, "status", "N/A"))
    print("Risk Score      :", getattr(transaction, "risk_score", "N/A"))
    print("Risk Level      :", getattr(transaction, "risk_level", "N/A"))

    reasons = getattr(transaction, "fraud_reasons", None) or []

    if reasons:
        print("Fraud Reasons   :", ", ".join(map(str, reasons)))

    print("-" * WIDTH)

def show_customers(services):
    heading("CUSTOMER MANAGEMENT")

    customer_id = input("Enter Customer ID: ").strip()

    if not customer_id:
        print("Customer ID is required.")
        return

    customer = services["customer_manager"].get_customer(customer_id)

    if customer is None:
        print("Customer not found.")
        return

    print("\nCustomer Details")
    print("-" * WIDTH)
    print("Customer ID :", getattr(customer, "customer_id", "N/A"))
    print("Name        :", getattr(customer, "name", "N/A"))
    print("Email       :", getattr(customer, "email", "N/A"))
    print("Phone       :", getattr(customer, "phone", "N/A"))

def show_account(services):
    heading("ACCOUNT MANAGEMENT")

    account_number = input("Enter Account Number: ").strip()

    if not account_number:
        print("Account number is required.")
        return

    account = services["account_manager"].get_account(account_number)

    if account is None:
        print("Account not found.")
        return

    print("\nAccount Details")
    print("-" * WIDTH)
    print("Account Number :", account.account_number)
    print("Customer ID    :", account.customer_id)
    print("Balance        :", money(account.balance))
    print("Status         :", getattr(account, "status", "N/A"))

def do_deposit(services):
    heading("DEPOSIT MONEY")

    account_number = input("Account Number: ").strip()
    amount = read_amount()

    if not account_number or amount is None:
        return

    account = services["account_manager"].get_account(account_number)

    if account is None:
        print("Account not found.")
        return

    previous_balance = account.balance

    transaction = DepositTransaction(amount, account_number)

    result = services["transaction_executor"].execute_deposit(transaction)

    display_transaction(result)

    updated_account = services["account_manager"].get_account(account_number)

    if updated_account:
        print("Previous Balance:", money(previous_balance))
        print("Updated Balance :", money(updated_account.balance))

def do_withdrawal(services):
    heading("WITHDRAW MONEY")

    account_number = input("Account Number: ").strip()
    amount = read_amount()

    if not account_number or amount is None:
        return

    account = services["account_manager"].get_account(account_number)

    if account is None:
        print("Account not found.")
        return

    previous_balance = account.balance

    transaction = WithdrawalTransaction(amount, account_number)

    result = services["transaction_executor"].execute_withdrawal(transaction)

    display_transaction(result)

    updated_account = services["account_manager"].get_account(account_number)

    if updated_account:
        print("Previous Balance:", money(previous_balance))
        print("Updated Balance :", money(updated_account.balance))

def do_transfer(services):
    heading("TRANSFER MONEY")

    source = input("Source Account Number: ").strip()
    destination = input("Destination Account Number: ").strip()

    if not source or not destination:
        print("Both account numbers are required.")
        return

    amount = read_amount()

    if amount is None:
        return

    source_account = services["account_manager"].get_account(source)
    destination_account = services["account_manager"].get_account(destination)

    if source_account is None or destination_account is None:
        print("One or both accounts were not found.")
        return

    source_before = source_account.balance
    destination_before = destination_account.balance

    transaction = TransferTransaction(amount, source, destination)

    result = services["transaction_executor"].execute_transfer(transaction)

    display_transaction(result)

    source_after = services["account_manager"].get_account(source)
    destination_after = services["account_manager"].get_account(destination)

    if source_after and destination_after:
        print("\nUpdated Account Balances")
        print("Source      :", money(source_before), "->", money(source_after.balance))
        print("Destination :", money(destination_before), "->", money(destination_after.balance))

def fraud_demo(services):
    heading("FRAUD DETECTION SIMULATION")

    print("This analyses a hypothetical transaction.")
    print("It does not execute a transaction or change balances.")

    account_number = input("\nAccount Number: ").strip()

    if not account_number:
        print("Account number is required.")
        return

    account = services["account_manager"].get_account(account_number)

    if account is None:
        print("Account not found.")
        return

    amount = read_amount()

    if amount is None:
        return

    executor = services["transaction_executor"]
    analyzer = getattr(executor, "risk_analyzer", None)

    if analyzer is None:
        print("Risk analyzer is not available through the executor.")
        return

    history = services["transaction_manager"].get_account_transactions(
        account_number
    )

    hypothetical = DepositTransaction(amount, account_number)

    result = analyzer.analyze_transaction(hypothetical, history)

    print("\nFraud Analysis Result")
    print("-" * WIDTH)
    print("Risk Score  :", result.get("risk_score", "N/A"))
    print("Risk Level  :", result.get("risk_level", "N/A"))
    print("Suspicious  :", result.get("is_suspicious", "N/A"))

    reasons = result.get("fraud_reasons", result.get("reasons", []))

    if reasons:
        print("Reasons     :", ", ".join(map(str, reasons)))

    print("Executed    : NO")

def show_history(services):
    heading("TRANSACTION HISTORY")

    account_number = input("Account Number: ").strip()

    if not account_number:
        print("Account number is required.")
        return

    account = services["account_manager"].get_account(account_number)

    if account is None:
        print("Account not found.")
        return

    transactions = services["transaction_manager"].get_account_transactions(
        account_number
    )

    if not transactions:
        print("No transactions found.")
        return

    print()
    print(f"{'TYPE':<18} {'AMOUNT':<18} {'STATUS':<15} {'RISK'}")
    print("-" * WIDTH)

    for transaction in transactions:
        print(
            f"{str(getattr(transaction, 'transaction_type', 'N/A')):<18}"
            f"{money(getattr(transaction, 'amount', 0)):<18}"
            f"{str(getattr(transaction, 'status', 'N/A')):<15}"
            f"{getattr(transaction, 'risk_level', 'N/A')}"
        )

def show_reports(services):
    heading("FINANCIAL REPORTS")

    generator = services["report_generator"]

    report_methods = [
        ("TRANSACTION SUMMARY", "generate_transaction_summary"),
        ("FRAUD REPORT", "generate_fraud_report"),
    ]

    for title, method_name in report_methods:
        print("\n" + title)
        print("-" * WIDTH)

        method = getattr(generator, method_name, None)

        if not callable(method):
            print("Report method is unavailable.")
            continue

        try:
            report = method()

            if isinstance(report, dict):
                for key, value in report.items():
                    print(f"{str(key).replace('_', ' ').title():<28}: {value}")
            else:
                print(report)

        except Exception as exc:
            print("Unable to generate report:", exc)

def database_status():
    heading("POSTGRESQL DATABASE STATUS")

    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT current_database(), current_timestamp;"
            )
            database_name, server_time = cursor.fetchone()

        print("Connection Status : SUCCESS")
        print("Database          :", database_name)
        print("Server Time       :", server_time)

    except Exception as exc:
        print("Connection Status : FAILED")
        print("Error             :", exc)

    finally:
        if connection is not None:
            connection.close()

def main():
    heading("INTELLIGENT FINANCIAL SYSTEM")

    print("AB INFOTECH - PYTHON DEVELOPER PROJECT")
    print("Live Demonstration")
    print("Date and Time:", datetime.now().strftime("%d-%m-%Y %I:%M:%S %p"))

    try:
        print("\nInitializing project services...")
        services = create_services()
        print("Project services initialized successfully.")

    except Exception as exc:
        print("\nService initialization failed.")
        print("Error:", exc)
        return

    menu = {
        "1": lambda: show_customers(services),
        "2": lambda: show_account(services),
        "3": lambda: do_deposit(services),
        "4": lambda: do_withdrawal(services),
        "5": lambda: do_transfer(services),
        "6": lambda: fraud_demo(services),
        "7": lambda: show_history(services),
        "8": lambda: show_reports(services),
        "9": database_status,
    }

    while True:
        heading("MAIN MENU")

        print("1. Customer Management")
        print("2. Account Management")
        print("3. Deposit Money")
        print("4. Withdraw Money")
        print("5. Transfer Money")
        print("6. Fraud Detection")
        print("7. Transaction History")
        print("8. Financial Reports")
        print("9. Database Connection Status")
        print("0. Exit")

        line()
        choice = input("Select an option: ").strip()

        if choice == "0":
            print("\nThank you for viewing the project.")
            break

        action = menu.get(choice)

        if action is None:
            print("Invalid choice. Please try again.")
            pause()
            continue

        try:
            action()
        except Exception as exc:
            print("\nOperation failed:", exc)

        pause()


if __name__ == "__main__":
    main()
