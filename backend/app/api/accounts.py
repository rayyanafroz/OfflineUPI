import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.models.account import Account
from backend.app.models.user import User
from backend.app.schemas.account import AccountCreate, AccountResponse
from backend.app.services import account_service

router = APIRouter(prefix="/accounts", tags=["accounts"])


def _to_response(account: Account, user: User) -> AccountResponse:
    return AccountResponse(
        id=account.id,
        user_id=user.id,
        owner_name=user.name,
        balance=account.balance,
        currency=account.currency,
        public_key=user.public_key,
        created_at=account.created_at,
    )


@router.post("", response_model=AccountResponse, status_code=status.HTTP_201_CREATED)
def create_account(
    payload: AccountCreate,
    db: Session = Depends(get_db),
) -> AccountResponse:
    account, user = account_service.create_account(
        db=db,
        name=payload.name,
        currency=payload.currency,
        public_key=payload.public_key,
    )
    return _to_response(account, user)


@router.get("", response_model=list[AccountResponse])
def list_accounts(db: Session = Depends(get_db)) -> list[AccountResponse]:
    rows = account_service.list_accounts(db)
    return [_to_response(account, user) for account, user in rows]


@router.get("/{account_id}", response_model=AccountResponse)
def get_account(
    account_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> AccountResponse:
    result = account_service.get_account(db, account_id)
    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found",
        )
    account, user = result
    return _to_response(account, user)