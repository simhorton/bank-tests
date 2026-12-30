from src.main.api.foundation.endpoint import Endpoint
from src.main.api.foundation.requesters.crud_requester import CrudRequester
from src.main.api.foundation.requesters.validate_crud_requester import ValidateCrudRequester
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.deposit_account_request import DepositAccountRequest
from src.main.api.models.repay_credit_request import RepayCreditRequest
from src.main.api.models.take_credit_request import TakeCreditRequest
from src.main.api.models.user_transfer_request import UserTransferRequest
from src.main.api.specs.request_specs import RequestSpecs
from src.main.api.specs.response_specs import ResponseSpecs
from src.main.api.steps.base_steps import BaseSteps


class UserSteps(BaseSteps):
    def create_account(self, create_user_request: CreateUserRequest):
        response = ValidateCrudRequester(
            RequestSpecs.auth_headers(
                username=create_user_request.username,
                password=create_user_request.password,
            ),
            Endpoint.CREATE_ACCOUNT,
            ResponseSpecs.request_created()
        ).post()
        return response

    def create_account_over_limit(self, create_user_request: CreateUserRequest):
        response = CrudRequester(
            RequestSpecs.auth_headers(
                username=create_user_request.username,
                password=create_user_request.password,
            ),
            Endpoint.CREATE_ACCOUNT,
            ResponseSpecs.request_conflict()
        ).post(None)
        return response

    def deposit_account(self, create_user_request: CreateUserRequest, deposit_account_request: DepositAccountRequest):
        response = ValidateCrudRequester(
            RequestSpecs.auth_headers(
                username=create_user_request.username,
                password=create_user_request.password,
            ),
            Endpoint.DEPOSIT_ACCOUNT,
            ResponseSpecs.request_ok()
        ).post(deposit_account_request)
        return response

    def transaction_account(self, create_user_request: CreateUserRequest, account_id: int):
        response = ValidateCrudRequester(
            RequestSpecs.auth_headers(
                username=create_user_request.username,
                password=create_user_request.password,
            ),
            Endpoint.TRANSACTION_ACCOUNT,
            ResponseSpecs.request_ok()
        ).get(account_id)
        return response

    def deposit_account_invalid(self, create_user_request: CreateUserRequest, deposit_account_request: DepositAccountRequest):
        response = CrudRequester(
            RequestSpecs.auth_headers(
                username=create_user_request.username,
                password=create_user_request.password,
            ),
            Endpoint.DEPOSIT_ACCOUNT,
            ResponseSpecs.request_bad()
        ).post(deposit_account_request)
        return response

    def transfer_account(self, create_user_request: CreateUserRequest, user_transfer_request: UserTransferRequest):
        response = ValidateCrudRequester(
            RequestSpecs.auth_headers(
                username=create_user_request.username,
                password=create_user_request.password,
            ),
            Endpoint.TRANSFER_ACCOUNT,
            ResponseSpecs.request_ok()
        ).post(user_transfer_request)
        return response

    def transfer_account_invalid(self, create_user_request: CreateUserRequest, user_transfer_request: UserTransferRequest):
        response = CrudRequester(
            RequestSpecs.auth_headers(
                username=create_user_request.username,
                password=create_user_request.password,
            ),
            Endpoint.TRANSFER_ACCOUNT,
            ResponseSpecs.request_bad()
        ).post(user_transfer_request)
        return response

    def take_credit(self, create_user_request: CreateUserRequest, take_credit_request: TakeCreditRequest):
        response = ValidateCrudRequester(
            RequestSpecs.auth_headers(
                username=create_user_request.username,
                password=create_user_request.password,
            ),
            Endpoint.TAKE_CREDIT,
            ResponseSpecs.request_created()
        ).post(take_credit_request)
        return response

    def take_credit_invalid(self, create_user_request: CreateUserRequest, take_credit_request):
        response = CrudRequester(
            RequestSpecs.auth_headers(
                username=create_user_request.username,
                password=create_user_request.password,
            ),
            Endpoint.TAKE_CREDIT,
            ResponseSpecs.request_forbidden()
        ).post(take_credit_request)
        return response

    def credit_history(self, create_user_request: CreateUserRequest):
        response = ValidateCrudRequester(
            RequestSpecs.auth_headers(
                username=create_user_request.username,
                password=create_user_request.password,
            ),
            Endpoint.CREDIT_HISTORY,
            ResponseSpecs.request_ok()
        ).get()
        return response

    def repay_credit(self, create_user_request: CreateUserRequest, repay_credit_request: RepayCreditRequest):
        response = ValidateCrudRequester(
            RequestSpecs.auth_headers(
                username=create_user_request.username,
                password=create_user_request.password,
            ),
            Endpoint.REPAY_CREDIT,
            ResponseSpecs.request_ok()
        ).post(repay_credit_request)
        return response

    def repay_credit_already_repaid(self, create_user_request: CreateUserRequest, repay_credit_request: RepayCreditRequest):
        response = CrudRequester(
            RequestSpecs.auth_headers(
                username=create_user_request.username,
                password=create_user_request.password,
            ),
            Endpoint.REPAY_CREDIT,
            ResponseSpecs.request_conflict()
        ).post(repay_credit_request)
        return response

    def repay_credit_invalid_amount(self, create_user_request: CreateUserRequest, repay_credit_request: RepayCreditRequest):
        response = CrudRequester(
            RequestSpecs.auth_headers(
                username=create_user_request.username,
                password=create_user_request.password,
            ),
            Endpoint.REPAY_CREDIT,
            ResponseSpecs.request_unprocessable_content()
        ).post(repay_credit_request)
        return response
