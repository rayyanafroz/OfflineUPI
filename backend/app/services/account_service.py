import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.account import Account
from backend.app.models.user import User

SYSTEM_ACCOUNT_ID = uuid.UUID("00000000-0000-0000-0000-000000000001")


def create_account(db:Session, name:str,currency: str = "INR",public_key: str | None=None) -> tuple[Account,User]:
    user= User(name=name,public_key=public_key)
    db.add(user)
    db.flush()

    account= Account(user_id=user.id,balance=0,currency=currency)
    db.add(account)

    db.commit()
    db.refresh(user)
    db.refresh(account)

    return account,user

def ensure_system_account(db:Session) -> None:
    if db.get(Account,SYSTEM_ACCOUNT_ID) is not None:
        return
    
    user = User(name="system")
    db.add(user)
    db.flush()

    account = Account(id=SYSTEM_ACCOUNT_ID,user_id=user.id,balance=0,is_system=True)
    db.add(account)

    db.commit()


def get_account(db:Session,account_id:uuid.UUID) -> tuple[Account,User] | None:
    stmt = select(Account,User)
    stmt = stmt.join(User, Account.user_id == User.id)
    stmt = stmt.where(Account.id==account_id)
    return db.execute(stmt).one_or_none()


def list_accounts(db:Session) -> list[tuple[Account,User]]:
    stmt = select(Account,User)
    stmt = stmt.join(User,Account.user_id==User.id)
    return db.execute(stmt).all()
