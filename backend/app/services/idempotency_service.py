import hashlib
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.ledger import IdempotencyRecord
from backend.app.models.transaction import Transaction
from backend.app.schemas.transaction import TransactionResponse, TransferRequest


def hash_request(payload:TransferRequest) -> str:
    text = payload.model_dump_json()

    return hashlib.sha256(text.encode()).hexdigest()


def find_record(db:Session,transaction_id:uuid.UUID) -> IdempotencyRecord | None:
    stmt = select(IdempotencyRecord)
    stmt = stmt.where(IdempotencyRecord.transaction_id == transaction_id)
    return db.scalars(stmt).one_or_none()


def save_record(db:Session,payload:TransferRequest,transaction:Transaction) -> None:
    body = TransactionResponse.model_validate(transaction).model_dump(mode="json")

    record = IdempotencyRecord(transaction_id=payload.id,
                            request_hash = hash_request(payload),
                            response_status = 201,
                            response_body = body)
    db.add(record)