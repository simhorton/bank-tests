import requests
from requests import Response
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.requests.requester import Post


class CreateAccountRequester(Post):
    def post(self, model=None) -> CreateAccountResponse:
        url=f"{self.base_url}/account/create"
        response = requests.post(
            url=url,
            headers=self.headers,
        )
        self.response_spec(response)
        return CreateAccountResponse(**response.json())

    def post_raw(self, model=None) -> Response:
        url = f"{self.base_url}/account/create"
        response = requests.post(
            url=url,
            headers=self.headers,
        )
        self.response_spec(response)
        return response

