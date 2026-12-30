import pytest
from sqlalchemy.orm import Session
from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.db.crud.user_crud import UserCrudDb as User


@pytest.mark.api
class TestCreateAccount:
    def test_create_account(self, db_session: Session, api_manager: ApiManager, create_user_request: CreateUserRequest):
        response = api_manager.user_steps.create_account(create_user_request)

        assert response.balance == 0, 'Баланс нового счёта не равен нулю'

        account_from_db = Account.get_account_by_db(db_session, response.id)

        assert account_from_db.id == response.id, 'Аккаунт не создан, id аккаунта нет в БД'
        assert account_from_db.balance is not None, 'Поле баланса для созданного аккаунта отсутствует в БД'

    def test_create_third_account_conflict(
            self,
            db_session: Session,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest
    ):
        api_manager.user_steps.create_account(create_user_request)

        api_manager.user_steps.create_account(create_user_request)

        response = api_manager.user_steps.create_account_over_limit(create_user_request)

        assert response.json()["error"] == "User already has maximum number of accounts(2)", (
            'Текст ошибки при превышении лимита счетов неверный'
        )

        user_from_db = User.get_user_by_username(db_session, create_user_request.username)
        accounts_count = Account.count_accounts_by_user_id(db_session, user_from_db.id)

        assert accounts_count == 2, 'В БД создан лишний счёт'
