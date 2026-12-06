from database.connection import get_connection
from werkzeug.security import generate_password_hash

class AuthRepository:

    def create_user(self, customer_id, password, role="CUSTOMER"):

        password_hash = generate_password_hash(password)

        query = """
            INSERT INTO api_users (customer_id, password_hash, role)
            VALUES (%s, %s, %s)
            RETURNING user_id;
        """

        connection = get_connection()

        try:
            with connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        query,
                        (customer_id, password_hash, role)
                    )
                    return cursor.fetchone()[0]
        finally:
            connection.close()

    def get_user_by_email(self, email):

        query = """
            SELECT
                u.user_id,
                u.customer_id,
                u.password_hash,
                u.role,
                u.is_active,
                c.email
            FROM api_users u
            JOIN customers c
                ON u.customer_id = c.customer_id
            WHERE LOWER(c.email) = LOWER(%s);
        """

        connection = get_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute(query, (email,))
                row = cursor.fetchone()

                if row is None:
                    return None

                return {
                    "user_id": row[0],
                    "customer_id": row[1],
                    "password_hash": row[2],
                    "role": row[3],
                    "is_active": row[4],
                    "email": row[5]
                }
        finally:
            connection.close()