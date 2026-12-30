from src.main.api.models.base_model import BaseModel


class Credit(BaseModel):
    creditId: int
    accountId: int
    amount: float
    termMonths: int
    balance: float
    createdAt: str


class CreditHistoryResponse(BaseModel):
    userId: int
    credits: list[Credit]

    def find_credit(self, credit_id: int) -> Credit | None:
        for credit in self.credits:
            if credit.creditId == credit_id:
                return credit
        return None
