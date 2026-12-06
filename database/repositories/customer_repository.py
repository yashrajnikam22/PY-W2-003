from database.connection import get_connection

class CustomerRepository:
    """Handles customer database operations."""

    def add_customer(self, customer):
        query = """
            INSERT INTO customers (
                customer_id, name, email, phone
            )
            VALUES (%s, %s, %s, %s)
            RETURNING customer_id;
        """
        connection = get_connection()

        try:
            with connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        query,
                        (
                            customer.customer_id,
                            customer.name,
                            customer.email,
                            customer.phone
                        )
                    )

                    return cursor.fetchone()[0]
                
        finally:
            connection.close()

    def get_customer(self, customer_id):
        query = """
            SELECT customer_id, name, email, phone
            FROM customers
            WHERE customer_id = %s;
        """

        connection = get_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute(query, (customer_id,))
                result = cursor.fetchone()

                if result is None:
                    return None

                return {
                    "customer_id": result[0],
                    "name": result[1],
                    "email": result[2],
                    "phone": result[3]
                }

        finally:
            connection.close()

    def get_all_customers(self):
        query = """
            SELECT customer_id, name, email, phone
            FROM customers
            ORDER BY customer_id;
        """
        connection = get_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute(query)
                results = cursor.fetchall()

                return [
                    {
                        "customer_id": row[0],
                        "name": row[1],
                        "email": row[2],
                        "phone": row[3]
                    }
                    for row in results
                ]

        finally:
            connection.close()

    def update_customer(self, customer):
        query = """
            UPDATE customers
            SET name = %s,
                email = %s,
                phone = %s
            WHERE customer_id = %s
            RETURNING customer_id;
        """

        connection = get_connection()
        try:
            with connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        query,
                        (
                            customer.name,
                            customer.email,
                            customer.phone,
                            customer.customer_id
                        )
                    )

                    return cursor.fetchone() is not None

        finally:
            connection.close()

    def delete_customer(self, customer_id):
        query = """
            DELETE FROM customers
            WHERE customer_id = %s
            RETURNING customer_id;
        """
        connection = get_connection()

        try:
            with connection:
                with connection.cursor() as cursor:
                    cursor.execute(query, (customer_id,))
                    return cursor.fetchone() is not None

        finally:
            connection.close()