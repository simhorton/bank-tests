import pytest
from sqlalchemy.orm import Session
from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.fixtures.accounts_fixture import TransferAccounts
from src.main.api.generators.data_generator import random_transfer_amount, MIN_TRANSFER
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.user_transfer_request import UserTransferRequest
from src.main.api.utils.helpers import subtract, add


@pytest.mark.api
class TestUserTransfer:
    def test_user_transfer_valid(
            self,
            db_session: Session,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest,
            transfer_accounts: TransferAccounts
    ):
        transfer_amount = random_transfer_amount(transfer_accounts.from_deposit_amount)

        from_account_db = Account.get_account_by_db(db_session, transfer_accounts.from_account_id)
        to_account_db = Account.get_account_by_db(db_session, transfer_accounts.to_account_id)

        from_balance_db_before = from_account_db.balance
        to_balance_db_before = to_account_db.balance

        transfer_request = UserTransferRequest(
            fromAccountId=transfer_accounts.from_account_id,
            toAccountId=transfer_accounts.to_account_id,
            amount=transfer_amount
        )
        transfer_response = api_manager.user_steps.transfer_account(create_user_request, transfer_request)

        db_session.refresh(from_account_db)
        from_balance_db_after = from_account_db.balance
        db_session.refresh(to_account_db)
        to_balance_db_after = to_account_db.balance

        assert from_balance_db_after == subtract(from_balance_db_before, transfer_amount), (
            'Баланс отправителя в БД после перевода неверный'
        )
        assert to_balance_db_after == add(to_balance_db_before, transfer_amount), (
            'Баланс получателя в БД после перевода неверный'
        )
        assert transfer_response.fromAccountId == transfer_accounts.from_account_id, (
            'В ответе перевода указан неверный счёт отправителя'
        )
        assert transfer_response.toAccountId == transfer_accounts.to_account_id, (
            'В ответе перевода указан неверный счёт получателя'
        )
        assert transfer_response.fromAccountIdBalance == subtract(
            transfer_accounts.from_deposit_amount,
            transfer_amount
        ), 'Баланс отправителя в ответе перевода неверный'

        to_transaction_response = api_manager.user_steps.transaction_account(
            create_user_request,
            transfer_accounts.to_account_id
        )

        assert to_transaction_response.balance == add(transfer_accounts.to_deposit_amount, transfer_amount), (
            'Баланс получателя после перевода неверный'
        )

    def test_user_transfer_invalid(
            self,
            db_session: Session,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest,
            transfer_accounts: TransferAccounts
    ):
        from_account_db = Account.get_account_by_db(db_session, transfer_accounts.from_account_id)
        to_account_db = Account.get_account_by_db(db_session, transfer_accounts.to_account_id)

        from_balance_db_before = from_account_db.balance
        to_balance_db_before = to_account_db.balance

        transfer_request = UserTransferRequest(
            fromAccountId=transfer_accounts.from_account_id,
            toAccountId=transfer_accounts.to_account_id,
            amount=subtract(MIN_TRANSFER, 1)
        )
        api_manager.user_steps.transfer_account_invalid(create_user_request, transfer_request)

        db_session.refresh(from_account_db)
        from_balance_db_after = from_account_db.balance
        db_session.refresh(to_account_db)
        to_balance_db_after = to_account_db.balance

        assert from_balance_db_after == from_balance_db_before, (
            'Баланс отправителя в БД изменился после отклонённого перевода'
        )
        assert to_balance_db_after == to_balance_db_before, (
            'Баланс получателя в БД изменился после отклонённого перевода'
        )

        from_transaction_response = api_manager.user_steps.transaction_account(
            create_user_request,
            transfer_accounts.from_account_id
        )

        assert from_transaction_response.balance == transfer_accounts.from_deposit_amount, (
            'Баланс отправителя изменился после отклонённого перевода'
        )

        to_transaction_response = api_manager.user_steps.transaction_account(
            create_user_request,
            transfer_accounts.to_account_id
        )

        assert to_transaction_response.balance == transfer_accounts.to_deposit_amount, (
            'Баланс получателя изменился после отклонённого перевода'
        )
