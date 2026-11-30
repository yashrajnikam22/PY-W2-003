
from functools import wraps
from decimal import Decimal
import logging
import inspect
from utils.logger import setup_logger

logger = setup_logger()

def log_execution(func):

    @wraps(func)
    def wrapper(*args, **kwargs):

        logger.info("Executing function: %s", func.__name__)

        try:
            result = func(*args, **kwargs)
            logger.info("Function completed: %s", func.__name__)
            return result

        except Exception:
            logger.exception("Function failed: %s", func.__name__)
            raise

    return wrapper

def validate_amount(func):

    signature = inspect.signature(func)

    @wraps(func)
    def wrapper(*args, **kwargs):

        bound = signature.bind(*args, **kwargs)
        bound.apply_defaults()

        amount = Decimal(str(bound.arguments["amount"]))

        if not amount.is_finite() or amount <= 0:
            raise ValueError("Amount must be greater than zero.")

        return func(*args, **kwargs)

    return wrapper
