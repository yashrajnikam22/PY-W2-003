from database.connection import get_connection

class TransactionRepository:
    """Handles transaction database operations."""

    def add_transaction(self, transaction):
        query = """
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
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING transaction_id;
        """
        connection = get_connection()

        try:
            with connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        query,
                        (
                            transaction.transaction_id,
                            transaction.amount,
                            transaction.transaction_type,
                            transaction.source_account,
                            transaction.destination_account,
                            transaction.timestamp,
                            transaction.status,
                            getattr(transaction, "risk_score", 0),
                            getattr(transaction, "risk_level", "LOW"),
                            getattr(transaction, "fraud_reasons", [])
                        )
                    )

                    return cursor.fetchone()[0]

        finally:
            connection.close()

    def get_transaction(self, transaction_id):
        query = """
            SELECT *
            FROM transactions
            WHERE transaction_id = %s;
        """
        connection = get_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute(query, (transaction_id,))
                result = cursor.fetchone()

                if result is None:
                    return None

                return self._convert_to_dict(result)

        finally:
            connection.close()

    def get_all_transactions(self):
        query = """
            SELECT *
            FROM transactions
            ORDER BY timestamp DESC;
        """
        connection = get_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute(query)
                results = cursor.fetchall()

                return [
                    self._convert_to_dict(row)
                    for row in results
                ]

        finally:
            connection.close()

    def get_account_transactions(self, account_number):
        query = """
            SELECT *
            FROM transactions
            WHERE source_account = %s
               OR destination_account = %s
            ORDER BY timestamp DESC;
        """
        connection = get_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    query,
                    (account_number, account_number)
                )

                results = cursor.fetchall()

                return [
                    self._convert_to_dict(row)
                    for row in results
                ]

        finally:
            connection.close()

    def update_transaction(self, transaction):
        query = """
            UPDATE transactions
            SET status = %s,
                risk_score = %s,
                risk_level = %s,
                fraud_reasons = %s
            WHERE transaction_id = %s
            RETURNING transaction_id;
        """
        connection = get_connection()

        try:
            with connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        query,
                        (
                            transaction.status,
                            getattr(transaction, "risk_score", 0),
                            getattr(transaction, "risk_level", "LOW"),
                            getattr(transaction, "fraud_reasons", []),
                            transaction.transaction_id
                        )
                    )

                    return cursor.fetchone() is not None

        finally:
            connection.close()

    @staticmethod
    def _convert_to_dict(row):
        return {
            "transaction_id": row[0],
            "amount": row[1],
            "transaction_type": row[2],
            "source_account": row[3],
            "destination_account": row[4],
            "timestamp": row[5],
            "status": row[6],
            "risk_score": row[7],
            "risk_level": row[8],
            "fraud_reasons": row[9]
        }