import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.account import Account
from backend.app.models.user import User
from backend.app.schemas.transaction import TransferRequest
from backend.app.services import transaction_service

SYSTEM_ACCOUNT_ID = uuid.UUID("00000000-0000-0000-0000-000000000001")

WELCOME_BONUS= 100_000

def give_welcome_bonus(db:Session,account_id:uuid.UUID) -> None:
    ensure_system_account(db)
    bonus = TransferRequest(id=uuid.uuid5(SYSTEM_ACCOUNT_ID,str(account_id)),amount=WELCOME_BONUS,payer_account_id=SYSTEM_ACCOUNT_ID,payee_account_id=account_id)
    
    transaction_service.transfer(db,bonus)


def create_account(db:Session, name:str,currency: str = "INR",public_key: str | None=None) -> tuple[Account,User]:
    user= User(name=name,public_key=public_key)
    db.add(user)
    db.flush()

    account= Account(user_id=user.id,balance=0,currency=currency)
    db.add(account)

    db.commit()
    if currency == "INR":
        give_welcome_bonus(db,account.id)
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
