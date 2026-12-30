from src.main.api.models.base_model import BaseModel


class TakeCreditResponse(BaseModel):
    # Расхождение со Swagger: в документации поле accountId, сервер возвращает id
    id: int
    amount: float
    termMonths: int
    balance: float
    creditId: int


