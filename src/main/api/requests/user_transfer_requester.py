from http import HTTPStatus
import requests
from requests import Response
from src.main.api.models.user_transfer_request import UserTransferRequest
from src.main.api.models.user_transfer_response import UserTransferResponse
from src.main.api.requests.requester import Post


class UserTransferRequester(Post):
    def post(self, user_transfer_request: UserTransferRequest) -> UserTransferResponse | Response:
        url = f"{self.base_url}/account/transfer"
        response = requests.post(
            url=url,
            json=user_transfer_request.model_dump(),
            headers=self.headers,
        )
        self.response_spec(response)
        if response.status_code == HTTPStatus.OK:
            return UserTransferResponse(**response.json())
        return response
