import pytest
from src.main.api.generators.data_generator import random_term_months, random_credit_amount_limited
from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.take_credit_request import TakeCreditRequest


@pytest.fixture
def credit_user_request(api_manager):
    user_request = RandomModelGenerator.generate(CreateUserRequest)
    user_request.role = "ROLE_CREDIT_SECRET"
    api_manager.admin_steps.create_user(user_request)
    return user_request


@pytest.fixture
def create_account_response(api_manager, credit_user_request):
    account_response = api_manager.user_steps.create_account(credit_user_request)
    return account_response


@pytest.fixture
def taken_credit(api_manager, credit_user_request, create_account_response):
    account_id = create_account_response.id
    # Сумма кредита 5000-9000, а не 5000-15000: для повторного погашения баланс счёта
    # должен быть равен сумме кредита, а один депозит не больше 9000
    amount_credit = random_credit_amount_limited()
    term_months = random_term_months()
    take_credit_request = TakeCreditRequest(
        accountId=account_id,
        amount=amount_credit,
        termMonths=term_months
    )
    credit_response = api_manager.user_steps.take_credit(credit_user_request, take_credit_request)
    return credit_response
