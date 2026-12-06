import logging
from decimal import Decimal, InvalidOperation
from database.connection import get_connection
from app.fraud_detection.risk_analyzer import RiskAnalyzer
from app.fraud_detection.fraud_rules import BLOCK_RISK_LEVELS

logger = logging.getLogger("financial_system")

class TransactionExecutor:

    def __init__(self, account_manager, transaction_manager):
        self.account_manager = account_manager
        self.transaction_manager = transaction_manager
        self.risk_analyzer = RiskAnalyzer()

    def execute_deposit(self, transaction):
        return self._execute(transaction, "DEPOSIT")

    def execute_withdrawal(self, transaction):
        return self._execute(transaction, "WITHDRAWAL")

    def execute_transfer(self, transaction):
        return self._execute(transaction, "TRANSFER")

    def _execute(self, transaction, expected_type):

        if transaction.status != "PENDING":
            raise ValueError("Transaction has already been processed.")

        transaction_type = transaction.transaction_type.upper()

        if transaction_type != expected_type:
            raise ValueError(f"Expected {expected_type} transaction.")

        try:
            self._validate_transaction(transaction)
            self._analyze_risk(transaction)

            if transaction.risk_level in BLOCK_RISK_LEVELS:
                raise ValueError(
                    f"Transaction blocked due to "
                    f"{transaction.risk_level} risk."
                )

            account_repository = (
                self.account_manager.account_repository
            )

            transaction_repository = (
                self.transaction_manager.transaction_repository
            )

            # Prevent mixed database and in-memory execution.
            if (account_repository is None) != (
                transaction_repository is None
            ):
                raise RuntimeError(
                    "Account and transaction repositories "
                    "must both be configured."
                )

            if account_repository is not None:
                self._execute_database_transaction(transaction)
            else:
                self._execute_memory_transaction(transaction)

            transaction.status = "COMPLETED"
            return transaction

        except Exception:
            transaction.status = "FAILED"
            self._record_failed_transaction(transaction)
            raise

    def _validate_transaction(self, transaction):

        try:
            amount = Decimal(str(transaction.amount))
        except (InvalidOperation, TypeError, ValueError):
            raise ValueError("Invalid transaction amount.")

        if not amount.is_finite() or amount <= 0:
            raise ValueError(
                "Transaction amount must be positive and finite."
            )

        if amount != amount.quantize(Decimal("0.01")):
            raise ValueError(
                "Transaction amount cannot have more than "
                "two decimal places."
            )

        transaction_type = transaction.transaction_type.upper()

        if transaction_type == "DEPOSIT":
            if not transaction.destination_account:
                raise ValueError(
                    "Destination account is required for deposit."
                )

            if transaction.source_account is not None:
                raise ValueError(
                    "Deposit cannot have a source account."
                )

        elif transaction_type == "WITHDRAWAL":
            if not transaction.source_account:
                raise ValueError(
                    "Source account is required for withdrawal."
                )

            if transaction.destination_account is not None:
                raise ValueError(
                    "Withdrawal cannot have a destination account."
                )

        elif transaction_type == "TRANSFER":
            if not transaction.source_account:
                raise ValueError(
                    "Source account is required for transfer."
                )

            if not transaction.destination_account:
                raise ValueError(
                    "Destination account is required for transfer."
                )

            if (
                transaction.source_account
                == transaction.destination_account
            ):
                raise ValueError(
                    "Cannot transfer to the same account."
                )

        else:
            raise ValueError("Unsupported transaction type.")

        transaction.amount = amount

    def _analyze_risk(self, transaction):

        risk_result = self.risk_analyzer.analyze_transaction(
            transaction,
            self.transaction_manager.get_all_transactions()
        )

        transaction.risk_score = risk_result["risk_score"]
        transaction.risk_level = risk_result["risk_level"]
        transaction.fraud_reasons = risk_result["reasons"]

    def _execute_database_transaction(self, transaction):

        amount = transaction.amount
        transaction_type = transaction.transaction_type.upper()

        account_numbers = []

        if transaction.source_account:
            account_numbers.append(transaction.source_account)

        if transaction.destination_account:
            account_numbers.append(transaction.destination_account)

        new_balances = {}

        connection = get_connection()

        try:
            with connection:
                with connection.cursor() as cursor:

                    locked_accounts = {}

                    for account_number in sorted(set(account_numbers)):

                        cursor.execute(
                            """
                            SELECT account_number, balance, status
                            FROM accounts
                            WHERE account_number = %s
                            FOR UPDATE;
                            """,
                            (account_number,)
                        )

                        row = cursor.fetchone()

                        if row is None:
                            raise ValueError(
                                f"Account {account_number} not found."
                            )

                        locked_accounts[row[0]] = {
                            "balance": Decimal(str(row[1])),
                            "status": row[2]
                        }

                    for account_number, data in locked_accounts.items():

                        if data["status"] != "Active":
                            raise ValueError(
                                f"Account {account_number} is not active."
                            )

                    if transaction_type == "DEPOSIT":

                        destination = transaction.destination_account

                        new_balances[destination] = (
                            locked_accounts[destination]["balance"]
                            + amount
                        )

                    elif transaction_type == "WITHDRAWAL":

                        source = transaction.source_account

                        current_balance = (
                            locked_accounts[source]["balance"]
                        )

                        if amount > current_balance:
                            raise ValueError("Insufficient balance!")

                        new_balances[source] = current_balance - amount

                    elif transaction_type == "TRANSFER":

                        source = transaction.source_account
                        destination = transaction.destination_account

                        source_balance = (
                            locked_accounts[source]["balance"]
                        )

                        if amount > source_balance:
                            raise ValueError("Insufficient balance!")

                        new_balances[source] = source_balance - amount

                        new_balances[destination] = (
                            locked_accounts[destination]["balance"]
                            + amount
                        )

                    for account_number, balance in new_balances.items():

                        cursor.execute(
                            """
                            UPDATE accounts
                            SET balance = %s
                            WHERE account_number = %s;
                            """,
                            (balance, account_number)
                        )

                        if cursor.rowcount != 1:
                            raise RuntimeError(
                                f"Failed to update account {account_number}."
                            )

                    cursor.execute(
                        """
                        INSERT INTO transactions (
                            transaction_id,
                            amount,
                            transaction_type,
                            source_account,
                            destination_account,
                            timestamp,
                            status,
                            risk_score,
                            risk_level,
                            fraud_reasons
                        )
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s);
                        """,
                        (
                            transaction.transaction_id,
                            amount,
                            transaction_type,
                            transaction.source_account,
                            transaction.destination_account,
                            transaction.timestamp,
                            "COMPLETED",
                            transaction.risk_score,
                            transaction.risk_level,
                            transaction.fraud_reasons
                        )
                    )

            for account_number, balance in new_balances.items():

                account = self.account_manager.accounts.get(
                    account_number
                )

                if account is not None:
                    account.balance = balance

            self.transaction_manager.transactions[
                transaction.transaction_id
            ] = transaction

        finally:
            connection.close()

    def _execute_memory_transaction(self, transaction):

        amount = transaction.amount
        transaction_type = transaction.transaction_type.upper()

        if transaction_type == "DEPOSIT":

            account = self.account_manager.get_account(
                transaction.destination_account
            )

            if account is None:
                raise ValueError("Destination account not found.")

            account.deposit(amount)

        elif transaction_type == "WITHDRAWAL":

            account = self.account_manager.get_account(
                transaction.source_account
            )

            if account is None:
                raise ValueError("Source account not found.")

            account.withdraw(amount)

        elif transaction_type == "TRANSFER":

            source = self.account_manager.get_account(
                transaction.source_account
            )

            destination = self.account_manager.get_account(
                transaction.destination_account
            )

            if source is None:
                raise ValueError("Source account not found.")

            if destination is None:
                raise ValueError("Destination account not found.")

            source.withdraw(amount)

            try:
                destination.deposit(amount)

            except Exception:
                source.deposit(amount)
                raise

        else:
            raise ValueError("Unsupported transaction type.")

        transaction.status = "COMPLETED"

        self.transaction_manager.add_transaction(transaction)

    def _record_failed_transaction(self, transaction):

        try:
            repository = (
                self.transaction_manager.transaction_repository
            )

            if repository is not None:

                existing = repository.get_transaction(
                    transaction.transaction_id
                )

                # Never overwrite an existing transaction.
                if existing is None:
                    repository.add_transaction(transaction)

            else:
                self.transaction_manager.transactions[
                    transaction.transaction_id
                ] = transaction

        except Exception:
            logger.exception(
                "Could not persist failed transaction %s",
                transaction.transaction_id
            )
