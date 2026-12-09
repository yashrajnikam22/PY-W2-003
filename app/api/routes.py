from decimal import Decimal
from datetime import date, datetime
from flask import Blueprint,request,jsonify,current_app,g
from app.transactions.transaction import DepositTransaction,WithdrawalTransaction,TransferTransaction
from app.api.validators import validate_amount,validate_account_number,validate_json_request
from app.api.security import require_auth,require_admin
from uuid import uuid4
from app.customers.customer import Customer


api = Blueprint("api", __name__, url_prefix="/api")
def get_services():
    return current_app.config["SERVICES"]

def serialize_transaction(transaction):

    return {
        "transaction_id": transaction.transaction_id,
        "amount": str(transaction.amount),
        "transaction_type": transaction.transaction_type,
        "source_account": transaction.source_account,
        "destination_account": transaction.destination_account,
        "timestamp": transaction.timestamp.isoformat(),
        "status": transaction.status,
        "risk_score": transaction.risk_score,
        "risk_level": transaction.risk_level,
        "fraud_reasons": transaction.fraud_reasons
    }

def make_json_safe(value):

    if isinstance(value, Decimal):
        return str(value)

    if isinstance(value, (datetime, date)):
        return value.isoformat()

    if isinstance(value, dict):
        return {
            key: make_json_safe(item)
            for key, item in value.items()
        }

    if isinstance(value, (list, tuple)):
        return [make_json_safe(item) for item in value]

    return value

def customer_can_access_account(account_number):

    account = get_services()["account_manager"].get_account(
        account_number
    )

    if account is None:
        return False

    user = g.current_user

    return (
        user["role"] == "ADMIN"
        or account.customer_id == user["customer_id"]
    )

@api.route("/health", methods=["GET"])
def health_check():

    return jsonify({
        "status": "success",
        "message": "Financial System API is running."
    }), 200

@api.route("/auth/login", methods=["POST"])
def login():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "status": "error",
            "message": "Request body must be a JSON object."
        }), 400

    email = data.get("email")
    password = data.get("password")

    if not isinstance(email, str) or not email.strip():
        return jsonify({
            "status": "error",
            "message": "Valid email is required."
        }), 400

    if not isinstance(password, str) or not password:
        return jsonify({
            "status": "error",
            "message": "Password is required."
        }), 400

    auth_service = current_app.config["AUTH_SERVICE"]

    result = auth_service.login(
        email.strip(),
        password
    )

    if result is None:
        return jsonify({
            "status": "error",
            "message": "Invalid credentials or inactive account."
        }), 401

    @api.route("/auth/register", methods=["POST"])
    def register():

        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "status": "error",
                "message": "Request body must be a JSON object."
            }), 400

    required_fields = [
        "name",
        "email",
        "phone",
        "password"
    ]

    missing_fields = [
        field for field in required_fields
        if not data.get(field)
    ]

    if missing_fields:
        return jsonify({
            "status": "error",
            "message": f"Missing required fields: {', '.join(missing_fields)}"
        }), 400

    name = data["name"].strip()
    email = data["email"].strip().lower()
    phone = data["phone"].strip()
    password = data["password"]

    if len(password) < 8:
        return jsonify({
            "status": "error",
            "message": "Password must contain at least 8 characters."
        }), 400

    customer_id = str(uuid4())

    customer = Customer(
        customer_id,
        name,
        email,
        phone
    )

    services = get_services()

    try:
        customer_added = services["customer_manager"].add_customer(customer)

        if not customer_added:
            return jsonify({
                "status": "error",
                "message": "Customer registration failed."
            }), 400

        user_id = current_app.config["AUTH_SERVICE"].auth_repository.create_user(
            customer_id,
            password
        )

        return jsonify({
            "status": "success",
            "message": "Registration successful.",
            "data": {
                "customer_id": customer_id,
                "user_id": user_id,
                "email": email
            }
        }), 201

    except Exception:
        current_app.logger.exception("Customer registration failed.")

        return jsonify({
            "status": "error",
            "message": "Registration could not be completed."
        }), 500


@api.route("/accounts/<account_number>", methods=["GET"])
@require_auth
def get_account(account_number):

    if not customer_can_access_account(account_number):
        return jsonify({
            "status": "error",
            "message": "Account not found or access denied."
        }), 404

    account = get_services()["account_manager"].get_account(
        account_number
    )

    return jsonify({
        "status": "success",
        "data": {
            "account_number": account.account_number,
            "customer_id": account.customer_id,
            "balance": str(account.balance),
            "account_status": account.status
        }
    }), 200

@api.route(
    "/accounts/<account_number>/transactions",
    methods=["GET"]
)
@require_auth
def get_account_transactions(account_number):

    if not customer_can_access_account(account_number):
        return jsonify({
            "status": "error",
            "message": "Account not found or access denied."
        }), 404

    transactions = get_services()[
        "transaction_manager"
    ].get_account_transactions(account_number)

    return jsonify({
        "status": "success",
        "count": len(transactions),
        "data": [
            serialize_transaction(transaction)
            for transaction in transactions
        ]
    }), 200

@api.route("/transactions/deposit", methods=["POST"])
@require_auth
def deposit():

    services = get_services()

    try:
        data = validate_json_request(
            request.get_json(silent=True),
            ["account_number", "amount"]
        )

        amount = validate_amount(data["amount"])

        account_number = validate_account_number(
            data["account_number"]
        )

        if not customer_can_access_account(account_number):
            return jsonify({
                "status": "error",
                "message": "Account not found or access denied."
            }), 404

        transaction = DepositTransaction(
            amount,
            account_number
        )

        result = services[
            "transaction_executor"
        ].execute_deposit(transaction)

        return jsonify({
            "status": "success",
            "message": "Deposit completed successfully.",
            "data": serialize_transaction(result)
        }), 201

    except ValueError as error:
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 400

@api.route("/transactions/withdrawal", methods=["POST"])
@require_auth
def withdrawal():

    services = get_services()

    try:
        data = validate_json_request(
            request.get_json(silent=True),
            ["account_number", "amount"]
        )

        amount = validate_amount(data["amount"])

        account_number = validate_account_number(
            data["account_number"]
        )

        if not customer_can_access_account(account_number):
            return jsonify({
                "status": "error",
                "message": "Account not found or access denied."
            }), 404

        transaction = WithdrawalTransaction(
            amount,
            account_number
        )

        result = services[
            "transaction_executor"
        ].execute_withdrawal(transaction)

        return jsonify({
            "status": "success",
            "message": "Withdrawal completed successfully.",
            "data": serialize_transaction(result)
        }), 201

    except ValueError as error:
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 400

@api.route("/transactions/transfer", methods=["POST"])
@require_auth
def transfer():

    services = get_services()

    try:
        data = validate_json_request(
            request.get_json(silent=True),
            [
                "source_account",
                "destination_account",
                "amount"
            ]
        )

        amount = validate_amount(data["amount"])

        source_account = validate_account_number(
            data["source_account"],
            "source_account"
        )

        destination_account = validate_account_number(
            data["destination_account"],
            "destination_account"
        )

        if source_account == destination_account:
            raise ValueError(
                "Cannot transfer to the same account."
            )

        if not customer_can_access_account(source_account):
            return jsonify({
                "status": "error",
                "message": "Source account not found or access denied."
            }), 404

        if not customer_can_access_account(destination_account):
            return jsonify({
                "status": "error",
                "message": "Destination account not found or access denied."
            }), 404

        transaction = TransferTransaction(
            amount,
            source_account,
            destination_account
        )

        result = services[
            "transaction_executor"
        ].execute_transfer(transaction)

        return jsonify({
            "status": "success",
            "message": "Transfer completed successfully.",
            "data": serialize_transaction(result)
        }), 201

    except ValueError as error:
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 400

@api.route("/reports/summary", methods=["GET"])
@require_admin
def transaction_summary():

    summary = get_services()[
        "report_generator"
    ].generate_transaction_summary()

    return jsonify({
        "status": "success",
        "data": make_json_safe(summary)
    }), 200

@api.route("/reports/fraud", methods=["GET"])
@require_admin
def fraud_report():

    report = get_services()[
        "report_generator"
    ].generate_fraud_report()

    return jsonify({
        "status": "success",
        "data": make_json_safe(report)
    }), 200
