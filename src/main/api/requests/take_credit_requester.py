from http import HTTPStatus
import requests
from requests import Response
from src.main.api.models.take_credit_request import TakeCreditRequest
from src.main.api.models.take_credit_response import TakeCreditResponse
from src.main.api.requests.requester import Post


class TakeCreditRequester(Post):
    def post(self, take_credit_request: TakeCreditRequest) -> TakeCreditResponse | Response:
        url = f"{self.base_url}/credit/request"
        response = requests.post(
            url=url,
            json=take_credit_request.model_dump(),
            headers=self.headers
        )
        self.response_spec(response)
        if response.status_code == HTTPStatus.CREATED:
            return TakeCreditResponse(**response.json())
        return response
