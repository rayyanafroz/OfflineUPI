import uuid
from pydantic import BaseModel,Field,ConfigDict
from datetime import datetime


class TransferRequest(BaseModel):
    id:uuid.UUID
    payer_account_id:uuid.UUID
    merchant_account_id:uuid.UUID
    amount:int = Field(gt=0)


class TransactionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id:uuid.UUID
    payer_account_id:uuid.UUID
    merchant_account_id:uuid.UUID
    status: str
    amount: int
    currency: str
    created_at: datetime