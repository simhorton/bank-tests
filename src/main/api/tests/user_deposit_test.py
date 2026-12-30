import pytest
from sqlalchemy.orm import Session
from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.generators.data_generator import random_deposit_amount, MIN_DEPOSIT
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.deposit_account_request import DepositAccountRequest
from src.main.api.utils.helpers import add, subtract


@pytest.mark.api
class TestDepositUser:
    def test_deposit_user_valid(
            self,
            db_session: Session,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest
    ):
        create_account_response = api_manager.user_steps.create_account(create_user_request)

        deposit_amount = random_deposit_amount()

        account_from_db = Account.get_account_by_db(db_session, create_account_response.id)
        balance_db_before = account_from_db.balance

        assert balance_db_before == create_account_response.balance, (
            'Остаток в БД не совпадает с остатком из ответа API при создании счёта'
        )

        deposit_account_request = DepositAccountRequest(accountId=create_account_response.id, amount=deposit_amount)
        deposit_response = api_manager.user_steps.deposit_account(create_user_request, deposit_account_request)

        assert deposit_response.balance == add(create_account_response.balance, deposit_amount), (
            'Баланс в ответе на депозит неверный'
        )

        db_session.refresh(account_from_db)
        balance_db_after = account_from_db.balance

        assert balance_db_after == add(balance_db_before, deposit_amount), (
            'Остаток в БД после внесения депозита неверный'
        )

        transaction_response = api_manager.user_steps.transaction_account(
            create_user_request,
            create_account_response.id
        )

        assert transaction_response.transactions[0].amount == deposit_amount, (
            'Сумма в записи об операции не совпадает с внесённым депозитом'
        )
        assert transaction_response.transactions[0].type == "deposit", 'Операция в истории записана не как депозит'

    def test_deposit_below_min_amount_rejected(
            self,
            db_session: Session,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest
    ):
        create_account_response = api_manager.user_steps.create_account(create_user_request)

        account_from_db = Account.get_account_by_db(db_session, create_account_response.id)
        balance_db_before = account_from_db.balance

        transaction_response_before = api_manager.user_steps.transaction_account(
            create_user_request,
            create_account_response.id
        )

        transactions_count_before = len(transaction_response_before.transactions)

        deposit_account_request = DepositAccountRequest(
            accountId=create_account_response.id,
            amount=subtract(MIN_DEPOSIT, 1)
        )
        api_manager.user_steps.deposit_account_invalid(create_user_request, deposit_account_request)

        db_session.refresh(account_from_db)
        balance_db_after = account_from_db.balance

        assert balance_db_after == balance_db_before, 'Остаток в БД изменился после отклонённого депозита'

        transaction_response_after = api_manager.user_steps.transaction_account(
            create_user_request,
            create_account_response.id
        )

        transactions_count_after = len(transaction_response_after.transactions)

        assert transaction_response_after.balance == create_account_response.balance, (
            'Баланс счёта изменился после отклонённого депозита'
        )
        assert transactions_count_before == transactions_count_after, (
            'Число транзакций изменилось после отклонённого депозита'
        )
