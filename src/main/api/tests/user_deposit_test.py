import pytest
from sqlalchemy.orm import Session
from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.deposit_account_request import DepositAccountRequest


@pytest.mark.api
class TestDepositUser:
    def test_deposit_user_valid(
            self,
            db_session: Session,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest
    ):
        create_account_response = api_manager.user_steps.create_account(create_user_request)

        balance_before = create_account_response.balance
        account_id = create_account_response.id
        deposit_amount = 1000

        account_from_db = Account.get_account_by_db(db_session, account_id)
        balance_db_before = account_from_db.balance

        assert balance_db_before == balance_before, (
            'Остаток в БД не совпадает с остатком из ответа API при создании счёта'
        )

        deposit_account_request = DepositAccountRequest(accountId=account_id, amount=deposit_amount)
        deposit_response = api_manager.user_steps.deposit_account(create_user_request, deposit_account_request)

        assert deposit_response.balance == balance_before + deposit_amount

        db_session.refresh(account_from_db)
        balance_db_after = account_from_db.balance

        assert balance_db_after == balance_db_before + deposit_amount, 'Остаток в БД после внесения депозита неверный'

        transaction_response = api_manager.user_steps.transaction_account(create_user_request, account_id)

        assert transaction_response.transactions[0].amount == deposit_amount
        assert transaction_response.transactions[0].type == "deposit"

    def test_deposit_below_min_amount_rejected(
            self,
            db_session: Session,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest
    ):
        create_account_response = api_manager.user_steps.create_account(create_user_request)

        balance_before = create_account_response.balance
        account_id = create_account_response.id
        deposit_amount_too_small = 999

        account_from_db = Account.get_account_by_db(db_session, account_id)
        balance_db_before = account_from_db.balance

        transaction_response_before = api_manager.user_steps.transaction_account(create_user_request, account_id)

        transactions_count_before = len(transaction_response_before.transactions)

        deposit_account_request = DepositAccountRequest(accountId=account_id, amount=deposit_amount_too_small)
        api_manager.user_steps.deposit_account_invalid(create_user_request, deposit_account_request)

        db_session.refresh(account_from_db)
        balance_db_after = account_from_db.balance

        assert balance_db_after == balance_db_before, 'Остаток в БД изменился после отклонённого депозита'

        transaction_response_after = api_manager.user_steps.transaction_account(create_user_request, account_id)

        transactions_count_after = len(transaction_response_after.transactions)

        assert transaction_response_after.balance == balance_before
        assert transactions_count_before == transactions_count_after
