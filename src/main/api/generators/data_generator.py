import random

MIN_DEPOSIT = 1000
MAX_DEPOSIT = 9000
MIN_TRANSFER = 500
MAX_TRANSFER = 10000
MIN_CREDIT = 5000
MAX_CREDIT = 15000
MIN_TERM_MONTHS = 1
MAX_TERM_MONTHS = 60


def random_deposit_amount() -> int:
    return random.randint(MIN_DEPOSIT, MAX_DEPOSIT)


def random_transfer_amount(max_amount: float) -> int:
    return random.randint(MIN_TRANSFER, int(min(max_amount, MAX_TRANSFER)))


def random_credit_amount() -> int:
    return random.randint(MIN_CREDIT, MAX_CREDIT)


def random_term_months() -> int:
    return random.randint(MIN_TERM_MONTHS, MAX_TERM_MONTHS)


def random_credit_amount_limited() -> int:
    # Не больше максимального депозита, так как для повторного погашения баланс должен быть равен сумме кредита
    return random.randint(MIN_CREDIT, MAX_DEPOSIT)
