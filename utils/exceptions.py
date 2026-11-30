
class BankingException(Exception):
    """Base exception for banking application."""
    pass


class InsufficientBalanceError(BankingException):
    pass


class InvalidAmountError(BankingException):
    pass


class AccountNotFoundError(BankingException):
    pass


class InactiveAccountError(BankingException):
    pass
