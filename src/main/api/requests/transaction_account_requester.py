from http import HTTPStatus
import requests
from requests import Response
from src.main.api.models.transaction_account_response import TransactionAccountResponse
from src.main.api.requests.requester import Get


class TransactionAccountRequester(Get):
    def get(self, account_id: int) -> TransactionAccountResponse | Response:
        url = f"{self.base_url}/account/transactions/{account_id}"
        response = requests.get(
            url=url,
            headers=self.headers
        )
        self.response_spec(response)
        if response.status_code == HTTPStatus.OK:
            return TransactionAccountResponse(**response.json())
        return response
