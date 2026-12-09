from itsdangerous import URLSafeTimedSerializer
from werkzeug.security import check_password_hash
from werkzeug.security import check_password_hash, generate_password_hash

class AuthService:

    def __init__(self, auth_repository, secret_key):
        if not secret_key:
            raise ValueError("API secret key is not configured.")

        self.auth_repository = auth_repository

        self.serializer = URLSafeTimedSerializer(
            secret_key,
            salt="financial-api-auth"
        )

    def login(self, email, password):

        user = self.auth_repository.get_user_by_email(email)

        if user is None or not user["is_active"]:
            return None

        if not check_password_hash(
            user["password_hash"],
            password
        ):
            return None

        token = self.serializer.dumps({
            "user_id": user["user_id"],
            "customer_id": user["customer_id"],
            "role": user["role"]
        })

        return {
            "access_token": token,
            "token_type": "Bearer",
            "expires_in": 3600
        }

    def verify_token(self, token):

        try:
            return self.serializer.loads(
                token,
                max_age=3600
            )
        except Exception:
            return None

    def register(self, customer_manager, auth_repository, customer):
        customer_id = customer_manager.add_customer(customer)

        if not customer_id:
            raise ValueError("Customer registration failed.")

        user_id = auth_repository.create_user(
            customer_id,
            customer.password
        )

        return {
            "user_id": user_id,
            "customer_id": customer_id,
            "message": "Registration successful."
        }
