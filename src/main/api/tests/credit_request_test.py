import pytest
from sqlalchemy.orm import Session
from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.fixtures.credit_fixture import create_account_response
from src.main.api.generators.data_generator import random_credit_amount, random_term_months
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.take_credit_request import TakeCreditRequest
from src.main.api.utils.helpers import add


@pytest.mark.api
class TestCreditRequest:
    def test_valid_credit_request(
            self,
            db_session: Session,
            api_manager: ApiManager,
            credit_user_request,
            create_account_response
    ):
        amount_credit = random_credit_amount()
        term_months = random_term_months()

        account_from_db = Account.get_account_by_db(db_session, create_account_response.id)
        balance_db_before = account_from_db.balance

        take_credit_request = TakeCreditRequest(
            accountId=create_account_response.id,
            amount=amount_credit,
            termMonths=term_months
        )
        credit_response = api_manager.user_steps.take_credit(credit_user_request, take_credit_request)

        db_session.refresh(account_from_db)
        balance_db_after = account_from_db.balance

        assert balance_db_after == add(balance_db_before, amount_credit), (
            'После запроса кредита баланс аккаунта в БД неверный'
        )

        assert credit_response.balance == add(create_account_response.balance, amount_credit), (
            'Баланс в ответе на запрос кредита неверный'
        )
        # Расхождение со Swagger: в документации поле accountId, сервер возвращает id
        # (в take_credit_response.py поле заменил)
        assert credit_response.id == create_account_response.id, 'В ответе на запрос кредита указан другой счёт'

        credit_history_response = api_manager.user_steps.credit_history(credit_user_request)

        assert credit_history_response.credits[0].accountId == create_account_response.id, (
            'Кредит в истории оформлен на другой счёт'
        )
        assert credit_history_response.credits[0].amount == amount_credit, (
            'Сумма кредита в истории неверная'
        )

    def test_credit_request_wrong_role_rejected(
            self,
            db_session: Session,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest
    ):
        create_account_response = api_manager.user_steps.create_account(create_user_request)

        amount_credit = random_credit_amount()
        term_months = random_term_months()

        account_from_db = Account.get_account_by_db(db_session, create_account_response.id)
        balance_db_before = account_from_db.balance

        transaction_response_before = api_manager.user_steps.transaction_account(
            create_user_request,
            create_account_response.id
        )

        transactions_count_before = len(transaction_response_before.transactions)

        take_credit_request = TakeCreditRequest(
            accountId=create_account_response.id,
            amount=amount_credit,
            termMonths=term_months
        )
        api_manager.user_steps.take_credit_invalid(create_user_request, take_credit_request)

        db_session.refresh(account_from_db)
        balance_db_after = account_from_db.balance

        assert balance_db_after == balance_db_before, 'Баланс в БД изменился после отклонённого кредита'

        transaction_response_after = api_manager.user_steps.transaction_account(
            create_user_request,
            create_account_response.id
        )

        transactions_count_after = len(transaction_response_after.transactions)

        assert transaction_response_after.balance == create_account_response.balance, (
            'Баланс счёта изменился после отклонённого кредита'
        )
        assert transactions_count_before == transactions_count_after, (
            'Число транзакций изменилось после отклонённого кредита'
        )

    # Второй негативный тест
    # (кредит на один банковский счёт уже одобрен, проверка, что запросить кредит на второй счёт нельзя)
    # Расхождение (POST /credit/request): Swagger описывает 403 (Only one active credit allowed per user),
    # сервер возвращает 404.
    # Проверку БД не добавлял: тест xfail из-за расхождения со Swagger
    @pytest.mark.xfail(strict=True, reason="Сервер возвращает 404 вместо 403 на второй кредит")
    def test_second_active_credit_rejected(self, api_manager, credit_user_request, create_account_response):
        amount_credit = random_credit_amount()
        term_months = random_term_months()

        first_credit_request = TakeCreditRequest(
            accountId=create_account_response.id,
            amount=amount_credit,
            termMonths=term_months
        )

        first_credit_response = api_manager.user_steps.take_credit(credit_user_request, first_credit_request)

        assert first_credit_response.balance == add(create_account_response.balance, amount_credit), (
            'Баланс в ответе на первый кредит неверный'
        )

        second_account_response = api_manager.user_steps.create_account(credit_user_request)

        second_credit_request = TakeCreditRequest(
            accountId=second_account_response.id,
            amount=amount_credit,
            termMonths=term_months
        )
        api_manager.user_steps.take_credit_invalid(credit_user_request, second_credit_request)

        transaction_response = api_manager.user_steps.transaction_account(credit_user_request, second_account_response.id)

        assert transaction_response.balance == second_account_response.balance, (
            'Баланс второго счёта изменился после отклонённого кредита'
        )
