import uuid
from pydantic import BaseModel,Field,ConfigDict,model_validator
from datetime import datetime


class TransferRequest(BaseModel):
    id:uuid.UUID
    payer_account_id:uuid.UUID
    merchant_account_id:uuid.UUID
    amount:int = Field(gt=0)
    @model_validator(mode="after")
    def accounts_must_differ(self):
        if self.payer_account_id==self.merchant_account_id:
            raise ValueError("different accounts must be used")
        return self


class TransactionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id:uuid.UUID
    payer_account_id:uuid.UUID
    merchant_account_id:uuid.UUID
    status: str
    amount: int
    currency: str
    created_at: datetime