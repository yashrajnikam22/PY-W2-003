from database.connection import get_connection

class AccountRepository:
    """Handles account database operations."""

    def add_account(self, account):
        query = """
            INSERT INTO accounts (
                account_number,
                customer_id,
                balance,
                status
            )
            VALUES (%s, %s, %s, %s)
            RETURNING account_number;
        """
        connection = get_connection()

        try:
            with connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        query,
                        (
                            account.account_number,
                            account.customer_id,
                            account.balance,
                            account.status
                        )
                    )

                    return cursor.fetchone()[0]

        finally:
            connection.close()

    def get_account(self, account_number):
        query = """
            SELECT account_number, customer_id, balance, status
            FROM accounts
            WHERE account_number = %s;
        """
        connection = get_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute(query, (account_number,))
                result = cursor.fetchone()

                if result is None:
                    return None

                return {
                    "account_number": result[0],
                    "customer_id": result[1],
                    "balance": result[2],
                    "status": result[3]
                }

        finally:
            connection.close()

    def get_accounts_by_customer(self, customer_id):
        query = """
            SELECT account_number, customer_id, balance, status
            FROM accounts
            WHERE customer_id = %s
            ORDER BY account_number;
        """
        connection = get_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute(query, (customer_id,))
                results = cursor.fetchall()

                return [
                    {
                        "account_number": row[0],
                        "customer_id": row[1],
                        "balance": row[2],
                        "status": row[3]
                    }
                    for row in results
                ]

        finally:
            connection.close()

    def update_balance(self, account_number, new_balance):
        query = """
            UPDATE accounts
            SET balance = %s
            WHERE account_number = %s
            RETURNING account_number;
        """
        connection = get_connection()

        try:
            with connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        query,
                        (new_balance, account_number)
                    )

                    return cursor.fetchone() is not None

        finally:
            connection.close()

    def update_status(self, account_number, new_status):
        query = """
            UPDATE accounts
            SET status = %s
            WHERE account_number = %s
            RETURNING account_number;
        """
        connection = get_connection()

        try:
            with connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        query,
                        (new_status, account_number)
                    )

                    return cursor.fetchone() is not None

        finally:
            connection.close()

    def delete_account(self, account_number):
        query = """
            DELETE FROM accounts
            WHERE account_number = %s
            RETURNING account_number;
        """
        connection = get_connection()

        try:
            with connection:
                with connection.cursor() as cursor:
                    cursor.execute(query, (account_number,))
                    return cursor.fetchone() is not None

        finally:
            connection.close()