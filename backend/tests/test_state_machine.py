import pytest

from backend.app.core.state_machine import InvalidTransition, assert_transition
from backend.app.models.transaction import TransactionStatus


def test_rejected_payment_cannot_be_confirmed():
    with pytest.raises(InvalidTransition):
        assert_transition(TransactionStatus.REJECTED,TransactionStatus.CONFIRMED)


def test_expired_payment_cannot_be_confirmed():
    with pytest.raises(InvalidTransition):
        assert_transition(TransactionStatus.EXPIRED,TransactionStatus.CONFIRMED)


def test_created_goes_to_pending():
    assert_transition(TransactionStatus.CREATED,TransactionStatus.PENDING)