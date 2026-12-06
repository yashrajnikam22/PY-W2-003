import os
from pathlib import Path
import psycopg2
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BASE_DIR / ".env"

load_dotenv(dotenv_path=ENV_FILE)

def get_connection():
    """
    Establish and return a PostgreSQL database connection.
    """

    required_variables = [
        "DB_HOST",
        "DB_PORT",
        "DB_NAME",
        "DB_USER",
        "DB_PASSWORD"
    ]

    missing_variables = [
        variable
        for variable in required_variables
        if not os.getenv(variable)
    ]

    if missing_variables:
        raise ValueError(
            f"Missing database configuration: {missing_variables}"
        )

    connection = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        connect_timeout=5
    )

    return connection


def test_database_connection():
    """
    Test the PostgreSQL database connection.
    """

    connection = None

    try:
        connection = get_connection()

        cursor = connection.cursor()
        cursor.execute("SELECT version();")

        version = cursor.fetchone()[0]

        print("Database connection successful!")
        print(f"PostgreSQL Version: {version}")

        cursor.close()

    except (psycopg2.Error, ValueError) as error:
        print(f"Database connection failed: {error}")

    finally:
        if connection is not None:
            connection.close()
            print("Database connection closed.")
