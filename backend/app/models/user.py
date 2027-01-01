import uuid
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, String, Text, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database.connection import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    # Nullable for now so we can test basic accounts before adding Ed25519 keys in Arch B.
    public_key: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    username: Mapped[str | None] = mapped_column(String(50),nullable=True,unique=True,index=True)
    password_hash: Mapped[str | None] = mapped_column(String(255),nullable=True)

    __table_args__ = (
        CheckConstraint("username ~ '^[a-z0-9_]{3,30}$'",name="ck_users_username_format"),
        CheckConstraint(("(username IS NULL) = (password_hash IS NULL)"),name="ck_users_credentials_paired")
    )