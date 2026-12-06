from getpass import getpass
from database.repositories.customer_repository import CustomerRepository
from database.repositories.auth_repository import AuthRepository

def main():

    customer_id = input("Enter existing customer ID: ").strip()

    customer = CustomerRepository().get_customer(customer_id)

    if customer is None:
        print("Customer not found.")
        return

    password = getpass("Create password (minimum 12 characters): ")
    confirm_password = getpass("Confirm password: ")

    if len(password) < 12:
        print("Password must contain at least 12 characters.")
        return

    if password != confirm_password:
        print("Passwords do not match.")
        return

    try:
        user_id = AuthRepository().create_user(
            customer_id,
            password
        )

        print(f"API user created successfully. User ID: {user_id}")

    except Exception as error:
        print(f"Could not create API user: {error}")

if __name__ == "__main__":
    main()
