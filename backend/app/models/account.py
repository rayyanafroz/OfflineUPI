import uuid
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    String,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database.connection import Base


class Account(Base):
    __tablename__ = "accounts"

    id: Mapped[uuid.UUID] = mapped_column(Uuid,primary_key=True,default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid,ForeignKey("users.id",ondelete="RESTRICT"),
                                               nullable=False,index=True)
    balance: Mapped[int] = mapped_column(BigInteger,default=0,nullable=False)
    currency: Mapped[str] = mapped_column(String(3),default="INR",nullable=False)
    is_system: Mapped[bool] = mapped_column(Boolean,default=False,nullable=False) 
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),
                                                server_default=func.now(),
                                                nullable=False)

    __table_args__ = (
        CheckConstraint("balance >= 0 OR is_system", name="ck_accounts_balance_non_negative"),
    )