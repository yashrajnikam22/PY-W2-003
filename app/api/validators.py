from decimal import Decimal, InvalidOperation

def validate_account_number(value, field_name="account_number"):

    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a string.")

    value = value.strip()

    if not value:
        raise ValueError(f"{field_name} is required.")

    if len(value) > 50:
        raise ValueError(f"{field_name} cannot exceed 50 characters.")

    return value

def validate_amount(value):

    if isinstance(value, bool) or value is None:
        raise ValueError("Amount must be a valid number.")

    try:
        amount = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Amount must be a valid number.")

    if not amount.is_finite():
        raise ValueError("Amount must be finite.")

    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")

    if amount.as_tuple().exponent < -2:
        raise ValueError("Amount cannot have more than 2 decimal places.")

    if amount >= Decimal("10000000000000"):
        raise ValueError("Amount exceeds the maximum supported value.")

    return amount

def validate_json_request(data, required_fields):

    if not isinstance(data, dict):
        raise ValueError("Request body must be a JSON object.")

    missing_fields = [
        field for field in required_fields
        if field not in data
    ]

    if missing_fields:
        raise ValueError(
            f"Missing required fields: {', '.join(missing_fields)}"
        )

    return data