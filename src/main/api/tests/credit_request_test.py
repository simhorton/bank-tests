import pytest
from sqlalchemy.orm import Session
from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.fixtures.credit_fixture import create_account_response
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.take_credit_request import TakeCreditRequest


@pytest.mark.api
class TestCreditRequest:
    def test_valid_credit_request(
            self,
            db_session: Session,
            api_manager: ApiManager,
            credit_user_request,
            create_account_response
    ):
        balance_before_credit = create_account_response.balance
        account_id = create_account_response.id
        amount_credit = 5000
        term_months = 12

        account_from_db = Account.get_account_by_db(db_session, account_id)
        balance_db_before = account_from_db.balance

        take_credit_request = TakeCreditRequest(
            accountId=account_id,
            amount=amount_credit,
            termMonths=term_months
        )
        credit_response = api_manager.user_steps.take_credit(credit_user_request, take_credit_request)

        db_session.refresh(account_from_db)
        balance_db_after = account_from_db.balance

        assert balance_db_after == balance_db_before + amount_credit, (
            'После запроса кредита баланс аккаунта в БД неверный'
        )

        assert credit_response.balance == balance_before_credit + amount_credit
        # Расхождение со Swagger: в документации поле accountId, сервер возвращает id
        # (в take_credit_response.py поле заменил)
        assert credit_response.id == account_id

        credit_history_response = api_manager.user_steps.credit_history(credit_user_request)

        assert credit_history_response.credits[0].accountId == account_id
        assert credit_history_response.credits[0].amount == amount_credit

    def test_invalid_1_credit_request(
            self,
            db_session: Session,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest
    ):
        create_account_response = api_manager.user_steps.create_account(create_user_request)

        balance_before_credit = create_account_response.balance
        account_id = create_account_response.id
        amount_credit = 5000
        term_months = 12

        account_from_db = Account.get_account_by_db(db_session, account_id)
        balance_db_before = account_from_db.balance

        transaction_response_before = api_manager.user_steps.transaction_account(create_user_request, account_id)

        transactions_count_before = len(transaction_response_before.transactions)

        take_credit_request = TakeCreditRequest(
            accountId=account_id,
            amount=amount_credit,
            termMonths=term_months
        )
        api_manager.user_steps.take_credit_invalid(create_user_request, take_credit_request)

        db_session.refresh(account_from_db)
        balance_db_after = account_from_db.balance

        assert balance_db_after == balance_db_before, 'Баланс в БД изменился после отклонённого кредита'

        transaction_response_after = api_manager.user_steps.transaction_account(create_user_request, account_id)

        transactions_count_after = len(transaction_response_after.transactions)

        assert transaction_response_after.balance == balance_before_credit
        assert transactions_count_before == transactions_count_after

    # Второй негативный тест
    # (кредит на один банковский счёт уже одобрен, проверка, что запросить кредит на второй счёт нельзя)
    # Расхождение (POST /credit/request): Swagger описывает 403 (Only one active credit allowed per user),
    # сервер возвращает 404.
    # Проверку БД не добавлял: тест xfail из-за расхождения со Swagger
    @pytest.mark.xfail(strict=True, reason="Сервер возвращает 404 вместо 403 на второй кредит")
    def test_invalid_2_credit_request(self, api_manager, credit_user_request, create_account_response):
        balance_before_credit = create_account_response.balance
        account_id_1 = create_account_response.id
        amount_credit = 5000
        term_months = 12

        take_credit_1_request = TakeCreditRequest(
            accountId=account_id_1,
            amount=amount_credit,
            termMonths=term_months
        )

        credit_1_response = api_manager.user_steps.take_credit(credit_user_request, take_credit_1_request)

        assert credit_1_response.balance == balance_before_credit + amount_credit

        account_2_response = api_manager.user_steps.create_account(credit_user_request)

        account_id_2 = account_2_response.id
        balance_before_fail_credit = account_2_response.balance

        take_credit_2_request = TakeCreditRequest(
            accountId=account_id_2,
            amount=amount_credit,
            termMonths=term_months
        )
        api_manager.user_steps.take_credit_invalid(credit_user_request, take_credit_2_request)

        transaction_response = api_manager.user_steps.transaction_account(credit_user_request, account_id_2)

        assert transaction_response.balance == balance_before_fail_credit
