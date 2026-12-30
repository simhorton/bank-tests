import pytest
from sqlalchemy.orm import Session
from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.models.deposit_account_request import DepositAccountRequest
from src.main.api.models.repay_credit_request import RepayCreditRequest
from src.main.api.utils.helpers import subtract
from src.main.api.utils.helpers import add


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
        account_from_db = Account.get_account_by_db(db_session, create_account_response.id)
        balance_db_before = account_from_db.balance

        repay_credit_request = RepayCreditRequest(
            creditId=taken_credit.creditId,
            accountId=create_account_response.id,
            amount=taken_credit.amount
        )
        credit_repay_response = api_manager.user_steps.repay_credit(credit_user_request, repay_credit_request)

        db_session.refresh(account_from_db)
        balance_db_after = account_from_db.balance

        assert balance_db_after == subtract(balance_db_before, taken_credit.amount), (
            'После погашения кредита баланс аккаунта в БД неверный'
        )

        assert credit_repay_response.amountDeposited == taken_credit.amount, 'В ответе погашения указана неверная сумма'
        assert credit_repay_response.creditId == taken_credit.creditId, 'В ответе погашения указан другой кредит'

        credit_history_response = api_manager.user_steps.credit_history(credit_user_request)

        repay_credit = credit_history_response.find_credit(taken_credit.creditId)

        assert repay_credit is not None, "Кредит не найден в истории"
        assert repay_credit.balance == 0, (
            'После полного погашения остаток долга в истории не равен нулю'
        )

    # Повторное погашение уже погашенного кредита: POST /credit/repay
    # Расхождение со Swagger: для этого случая 409 в документации не описан
    # (описаны 400, 403, 404 и 422 «Сумма превышает остаток долга»)
    # Сервер возвращает 409 {"error": "The credit has already been repaid"},
    # тест написан под фактическое поведение
    def test_repeat_repay_rejected(
            self,
            db_session: Session,
            api_manager: ApiManager,
            credit_user_request,
            create_account_response,
            taken_credit
    ):
        repay_credit_request = RepayCreditRequest(
            creditId=taken_credit.creditId,
            accountId=create_account_response.id,
            amount=taken_credit.amount
        )
        api_manager.user_steps.repay_credit(credit_user_request, repay_credit_request)

        # Вносим сумму, достаточную для погашения, чтобы отказ был именно из-за повторного погашения
        deposit_account_request = DepositAccountRequest(
            accountId=create_account_response.id,
            amount=taken_credit.amount
        )
        deposit_response = api_manager.user_steps.deposit_account(credit_user_request, deposit_account_request)

        balance_before_fail_repay = deposit_response.balance

        account_from_db = Account.get_account_by_db(db_session, create_account_response.id)
        balance_db_before = account_from_db.balance

        api_manager.user_steps.repay_credit_already_repaid(credit_user_request, repay_credit_request)

        db_session.refresh(account_from_db)
        balance_db_after = account_from_db.balance

        assert balance_db_after == balance_db_before, (
            'После повторного погашения кредита баланс аккаунта в БД изменился'
        )

        transaction_response = api_manager.user_steps.transaction_account(
            credit_user_request,
            create_account_response.id
        )

        assert transaction_response.balance == balance_before_fail_repay, (
                'Баланс счёта изменился после отклонённого повторного погашения'
        )

    # Второй негативный тест (пробуем закрыть кредит меньшей и большей суммой по граничным значениям)
    @pytest.mark.parametrize('delta', [-0.01, 0.01])
    def test_repay_wrong_amount_rejected(
            self,
            db_session: Session,
            api_manager: ApiManager,
            credit_user_request,
            create_account_response,
            taken_credit,
            delta
    ):
        repay_amount = add(taken_credit.amount, delta)
        account_from_db = Account.get_account_by_db(db_session, create_account_response.id)
        balance_db_before = account_from_db.balance

        credit_history_before = api_manager.user_steps.credit_history(credit_user_request)

        credit_before = credit_history_before.find_credit(taken_credit.creditId)

        assert credit_before is not None, "Кредит не найден в истории"
        credit_balance_before_fail_repay = credit_before.balance

        repay_credit_request = RepayCreditRequest(
            creditId=taken_credit.creditId,
            accountId=create_account_response.id,
            amount=repay_amount
        )
        api_manager.user_steps.repay_credit_invalid_amount(credit_user_request, repay_credit_request)

        db_session.refresh(account_from_db)
        balance_db_after = account_from_db.balance

        assert balance_db_after == balance_db_before, (
            'После погашения кредита недопустимой суммой баланс аккаунта в БД изменился'
        )

        credit_history_after = api_manager.user_steps.credit_history(credit_user_request)

        credit_after = credit_history_after.find_credit(taken_credit.creditId)

        assert credit_after is not None, "Кредит не найден в истории"
        assert credit_after.balance == credit_balance_before_fail_repay, (
            'Остаток долга изменился после погашения недопустимой суммой'
        )
