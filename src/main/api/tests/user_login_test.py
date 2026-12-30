import pytest
from src.main.api.models.login_user_request import LoginUserRequest
from src.main.api.configs.config import Config


@pytest.mark.api
class TestUserLogin:
    def test_login_admin(self, api_manager):
        login_user_request = LoginUserRequest(
            username=Config.fetch('adminUsername'),
            password=Config.fetch('adminPassword')
        )

        response = api_manager.admin_steps.login_user(login_user_request)

        assert login_user_request.username == response.user.username, (
            'Имя пользователя в ответе не совпадает с именем админа'
        )
        assert response.user.role == "ROLE_ADMIN", 'Роль в ответе не ROLE_ADMIN'

    def test_login_user(self, api_manager, create_user_request):
        response = api_manager.admin_steps.login_user(create_user_request)

        assert create_user_request.username == response.user.username, (
            'Имя пользователя в ответе не совпадает с именем созданного пользователя'
        )
        assert response.user.role == 'ROLE_USER', 'Роль в ответе не ROLE_USER'
