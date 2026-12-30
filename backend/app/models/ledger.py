import uuid
from datetime import datetime
from enum import StrEnum
from typing import Any

from sqlalchemy import (
    JSON,
    BigInteger,
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database.connection import Base


class EntryType(StrEnum):
    DEBIT ="DEBIT"
    CREDIT = "CREDIT"

class LedgerEntry(Base):
    __tablename__ = "ledger_entries"

    id : Mapped[uuid.UUID] = mapped_column(Uuid,primary_key=True,nullable=False,default=uuid.uuid4)
    transaction_id: Mapped[uuid.UUID] = mapped_column(Uuid,ForeignKey("transactions.id",ondelete="RESTRICT"),nullable=False,index=True)
    account_id : Mapped[uuid.UUID] = mapped_column(Uuid,ForeignKey("accounts.id",ondelete="RESTRICT"),nullable=False,index=True)
    entry_type : Mapped[EntryType] = mapped_column(Enum(EntryType,native_enum=False,length=10),nullable=False)
    amount : Mapped[int] = mapped_column(BigInteger,nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),server_default=func.now(),nullable=False)
    __table_args__=(
    CheckConstraint("amount>0",
                    name="ck_ledger_entries_amount_positive"),

    UniqueConstraint("transaction_id","entry_type",
                     name="uq_ledger_entries_transaction_type"))


class IdempotencyRecord(Base):
    __tablename__ = "idempotency_records"

    id : Mapped[uuid.UUID] = mapped_column(Uuid,primary_key=True,default=uuid.uuid4)
    transaction_id: Mapped[uuid.UUID] = mapped_column(Uuid,unique=True,nullable=False,index=True)
    request_hash: Mapped[str] = mapped_column(String(64),nullable=False)
    response_status : Mapped[int] = mapped_column(Integer,nullable=False)
    response_body: Mapped[dict[str,Any]] = mapped_column(JSON,nullable=False)
    processed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False)