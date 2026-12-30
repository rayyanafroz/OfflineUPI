import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.core.state_machine import assert_transition
from backend.app.models.account import Account
from backend.app.models.transaction import (
    ArchitectureType,
    Transaction,
    TransactionStatus,
)
from backend.app.schemas.transaction import TransferRequest
from backend.app.services import idempotency_service, ledger_service


class AccountNotFound(Exception):
    pass

class CurrencyMismatch(Exception):
    pass
class IdempotencyConflict(Exception):
    pass

def _move(transaction: Transaction, new: TransactionStatus) -> None:
    assert_transition(transaction.status, new)
    transaction.status = new

def get_transaction(db:Session,transaction_id:uuid.UUID):
    return db.get(Transaction,transaction_id)
    

def transfer(db: Session, payload: TransferRequest):
    stmt = select(Account).where(Account.id.in_([payload.payer_account_id,payload.payee_account_id]))
    stmt = stmt.order_by(Account.id)
    stmt = stmt.with_for_update()
    accounts = {account.id: account for account in db.scalars(stmt).all()}
    record = idempotency_service.find_record(db,payload.id)
    if record is not None:
        if record.request_hash != idempotency_service.hash_request(payload):
            raise IdempotencyConflict()
        return db.get(Transaction,payload.id)
        
    payer = accounts.get(payload.payer_account_id)
    payee = accounts.get(payload.payee_account_id)

    if payer is None or payee is None:
        raise AccountNotFound()

    if payer.currency != payee.currency:
        raise CurrencyMismatch()

    has_funds = payer.is_system or payer.balance >= payload.amount 

    transaction = Transaction(id=payload.id,payer_account_id = payload.payer_account_id,
    payee_account_id=payload.payee_account_id,amount=payload.amount,currency=payer.currency,
    architecture=ArchitectureType.LOCAL_WALLET,
    status=TransactionStatus.CREATED,)

    db.add(transaction)
    db.flush()

    _move(transaction,TransactionStatus.RECEIVED)
    _move(transaction,TransactionStatus.PROCESSING)
    if has_funds:
        payer.balance -= payload.amount
        payee.balance += payload.amount
        ledger_service.record_transfer(db,transaction)
        _move(transaction,TransactionStatus.CONFIRMED)
    else:
        _move(transaction,TransactionStatus.REJECTED)
        transaction.failure_reason = "insufficient funds"
    idempotency_service.save_record(db,payload,transaction)
    db.commit()
    return transaction