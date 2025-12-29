from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class OperationRepresentation(BaseModel):
    id: int
    type: str
    amount: float
    carbon_score: float
    user_email: Optional[str] = None
    created_at: Optional[datetime] = None

    @classmethod
    def from_model(cls, operation_model):
        return cls(
            id=operation_model.id,
            type=operation_model.type,
            amount=operation_model.amount,
            carbon_score=operation_model.carbon_score,
            user_email=operation_model.user_email,
            created_at=operation_model.created_at,
        )
