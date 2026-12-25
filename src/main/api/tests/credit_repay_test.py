import pytest
from sqlalchemy.orm import Session
from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.models.deposit_account_request import DepositAccountRequest
from src.main.api.models.repay_credit_request import RepayCreditRequest


@pytest.mark.api
class TestCreditRepay:
    def test_valid_credit_repay(
            self,
            db_session: Session,
            api_manager: ApiManager,
            credit_user_request,
            create_account_response,
            taken_credit
    ):
        credit_id = taken_credit.creditId
        account_id = create_account_response.id
        credit_amount = taken_credit.amount

        account_from_db = Account.get_account_by_db(db_session, account_id)
        balance_db_before = account_from_db.balance

        repay_credit_request = RepayCreditRequest(
            creditId=credit_id,
            accountId=account_id,
            amount=credit_amount
        )
        credit_repay_response = api_manager.user_steps.repay_credit(credit_user_request, repay_credit_request)

        db_session.refresh(account_from_db)
        balance_db_after = account_from_db.balance

        assert balance_db_after == balance_db_before - credit_amount, (
            'После погашения кредита баланс аккаунта в БД неверный'
        )

        assert credit_repay_response.amountDeposited == credit_amount
        assert credit_repay_response.creditId == credit_id

        credit_history_response = api_manager.user_steps.credit_history(credit_user_request)

        repay_credit = credit_history_response.find_credit(credit_id)

        assert repay_credit is not None, "Кредит не найден в истории"
        assert repay_credit.balance == 0

    # Повторное погашение уже погашенного кредита: POST /credit/repay
    # Расхождение со Swagger: для этого случая 409 в документации не описан
    # (описаны 400, 403, 404 и 422 «Сумма превышает остаток долга»)
    # Сервер возвращает 409 {"error": "The credit has already been repaid"},
    # тест написан под фактическое поведение
    def test_invalid_1_credit_repay(
            self,
            db_session: Session,
            api_manager: ApiManager,
            credit_user_request,
            create_account_response,
            taken_credit
    ):
        credit_id = taken_credit.creditId
        account_id = create_account_response.id
        credit_amount = taken_credit.amount

        repay_credit_request = RepayCreditRequest(
            creditId=credit_id,
            accountId=account_id,
            amount=credit_amount
        )
        api_manager.user_steps.repay_credit(credit_user_request, repay_credit_request)

        deposit_amount_enough_for_repay = credit_amount

        deposit_account_request = DepositAccountRequest(accountId=account_id, amount=deposit_amount_enough_for_repay)
        deposit_response = api_manager.user_steps.deposit_account(credit_user_request, deposit_account_request)

        balance_before_fail_repay = deposit_response.balance

        account_from_db = Account.get_account_by_db(db_session, account_id)
        balance_db_before = account_from_db.balance

        api_manager.user_steps.repay_credit_already_repaid(credit_user_request, repay_credit_request)

        db_session.refresh(account_from_db)
        balance_db_after = account_from_db.balance

        assert balance_db_after == balance_db_before, (
            'После повторного погашения кредита баланс аккаунта в БД изменился'
        )

        transaction_response = api_manager.user_steps.transaction_account(credit_user_request, account_id)

        assert transaction_response.balance == balance_before_fail_repay

    # Второй негативный тест (пробуем закрыть кредит меньшей и большей суммой по граничным значениям)
    # Границы рассчитаны для кредита 5000
    @pytest.mark.parametrize(
        'repay_amount',
        [
            4999.99,
            5000.01
        ]
    )
    def test_invalid_2_credit_repay(
            self,
            db_session: Session,
            api_manager: ApiManager,
            credit_user_request,
            create_account_response,
            taken_credit,
            repay_amount
    ):
        credit_id = taken_credit.creditId
        account_id = create_account_response.id

        account_from_db = Account.get_account_by_db(db_session, account_id)
        balance_db_before = account_from_db.balance

        credit_history_before = api_manager.user_steps.credit_history(credit_user_request)

        credit_before = credit_history_before.find_credit(credit_id)

        assert credit_before is not None, "Кредит не найден в истории"
        credit_balance_before_fail_repay = credit_before.balance

        repay_credit_request = RepayCreditRequest(
            creditId=credit_id,
            accountId=account_id,
            amount=repay_amount
        )
        api_manager.user_steps.repay_credit_invalid_amount(credit_user_request, repay_credit_request)

        db_session.refresh(account_from_db)
        balance_db_after = account_from_db.balance

        assert balance_db_after == balance_db_before, (
            'После погашения кредита недопустимой суммой баланс аккаунта в БД изменился'
        )

        credit_history_after = api_manager.user_steps.credit_history(credit_user_request)

        credit_after = credit_history_after.find_credit(credit_id)

        assert credit_after is not None, "Кредит не найден в истории"
        assert credit_after.balance == credit_balance_before_fail_repay
