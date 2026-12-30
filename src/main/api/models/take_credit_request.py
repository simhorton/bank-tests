from src.main.api.models.base_model import BaseModel


class TakeCreditRequest(BaseModel):
    accountId: int
    amount: int
    termMonths: int