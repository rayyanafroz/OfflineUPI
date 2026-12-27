from backend.app.models.transaction import TransactionStatus


ALLOWED_TRANSITIONS: dict[TransactionStatus,set[TransactionStatus]] ={
    TransactionStatus.CREATED:{TransactionStatus.PENDING,TransactionStatus.RECEIVED},
    TransactionStatus.PENDING:{TransactionStatus.RECEIVED,TransactionStatus.EXPIRED},
    TransactionStatus.RECEIVED:{TransactionStatus.PROCESSING,TransactionStatus.EXPIRED},
    TransactionStatus.PROCESSING:{TransactionStatus.CONFIRMED,TransactionStatus.REJECTED},
    TransactionStatus.CONFIRMED: set(),
    TransactionStatus.REJECTED:set(),
    TransactionStatus.EXPIRED:set(),
}

class InvalidTransition(Exception):
    pass


def assert_transition(current:TransactionStatus,new:TransactionStatus) -> None:
    if new not in ALLOWED_TRANSITIONS[current]:
        raise InvalidTransition(F"cannot move from {current} to {new}")