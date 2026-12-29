from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

import uuid

from backend.app.schemas.transaction import TransactionResponse,TransferRequest
from backend.app.services import transaction_service
from backend.app.database.connection import get_db



router = APIRouter(prefix="/transactions",tags=["transactions"])


@router.post("", response_model=TransactionResponse,status_code=status.HTTP_201_CREATED)
def create_transfer(payload:TransferRequest, db:Session=Depends(get_db)):
    try:
        return transaction_service.transfer(db,payload)
    except transaction_service.AccountNotFound:
        raise HTTPException(status_code=404,detail="Account not found")
    except transaction_service.CurrencyMismatch:
        raise HTTPException(status_code=422,detail="Currency mismatch")
    except transaction_service.IdempotencyConflict:
        raise HTTPException(status_code=409,detail="Idempotency conflict")

@router.get("/{transaction_id}",response_model=TransactionResponse)
def get_transaction(transaction_id:uuid.UUID,db:Session=Depends(get_db)):
    result = transaction_service.get_transaction(db,transaction_id)
    if result is None:
        raise HTTPException(status_code=404,detail="Transaction not found")
    return result