import uuid
from sqlalchemy import select
from sqlalchemy.orm import Session
from backend.app.models.account import Account
from backend.app.models.user import User


def create_account(db:Session, name:str,currency: str = "INR",public_key= str | None=None) -> tuple[Account,User]:
    