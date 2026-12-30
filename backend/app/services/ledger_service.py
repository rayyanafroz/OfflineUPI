from sqlalchemy.orm import Session

from backend.app.models.transaction import Transaction
from backend.app.models.ledger import EntryType, LedgerEntry


def record_transfer(db:Session,transaction:Transaction):
    debit = LedgerEntry(
        transaction_id=transaction.id,
        account_id=transaction.payer_account_id,
        entry_type=EntryType.DEBIT,
        amount=transaction.amount,
    )
    db.add(debit)

    credit = LedgerEntry(
        transaction_id=transaction.id,
        account_id=transaction.merchant_account_id,
        entry_type = EntryType.CREDIT,
        amount=transaction.amount,
    )
    db.add(credit)