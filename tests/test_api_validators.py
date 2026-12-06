import pytest
from decimal import Decimal
from app.api.validators import validate_amount,validate_account_number,validate_json_request

def test_valid_amount():
    assert validate_amount("500") == Decimal("500")
    assert validate_amount("250.50") == Decimal("250.50")

@pytest.mark.parametrize(
    "amount",
    ["0", "-100", "NaN", "Infinity", "abc", "100.999", None, True]
)
def test_invalid_amount(amount):

    with pytest.raises(ValueError):
        validate_amount(amount)

def test_valid_account_number():
    assert validate_account_number("ACC001") == "ACC001"

@pytest.mark.parametrize(
    "account_number",
    ["", "   ", None, 123, "A" * 51]
)
def test_invalid_account_number(account_number):

    with pytest.raises(ValueError):
        validate_account_number(account_number)

def test_missing_request_fields():

    with pytest.raises(ValueError):
        validate_json_request(
            {"amount": "500"},
            ["account_number", "amount"]
        )

def test_non_object_request():

    with pytest.raises(ValueError):
        validate_json_request(
            None,
            ["account_number", "amount"]
        )
