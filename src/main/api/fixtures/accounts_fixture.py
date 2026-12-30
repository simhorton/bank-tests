from dataclasses import dataclass
import pytest
from src.main.api.generators.data_generator import random_deposit_amount
from src.main.api.models.deposit_account_request import DepositAccountRequest


@dataclass
class TransferAccounts:
    from_account_id: int
    to_account_id: int
    from_deposit_amount: float
    to_deposit_amount: float


@pytest.fixture
def transfer_accounts(api_manager, create_user_request):
    from_account_response = api_manager.user_steps.create_account(create_user_request)

    from_deposit_amount = random_deposit_amount()
    from_account_id = from_account_response.id

    from_deposit_request = DepositAccountRequest(accountId=from_account_id, amount=from_deposit_amount)
    api_manager.user_steps.deposit_account(create_user_request, from_deposit_request)

    to_account_response = api_manager.user_steps.create_account(create_user_request)

    to_deposit_amount = random_deposit_amount()
    to_account_id = to_account_response.id

    to_deposit_request = DepositAccountRequest(accountId=to_account_id, amount=to_deposit_amount)
    api_manager.user_steps.deposit_account(create_user_request, to_deposit_request)
    return TransferAccounts(
        from_account_id=from_account_id,
        to_account_id=to_account_id,
        from_deposit_amount=from_deposit_amount,
        to_deposit_amount=to_deposit_amount
    )
