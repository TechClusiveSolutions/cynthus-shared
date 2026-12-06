"""AccessRequestStatus unit tests for the Cynthus project"""

from itertools import product

import pytest

from cynthus.core.resource import AccessRequestStatus

VALUES = ['pending', 'allowed', 'denied', 'expired']
CLOSED = ['allowed', 'denied', 'expired']


def test_values():
    assert [status.value for status in AccessRequestStatus] == VALUES


@pytest.mark.parametrize('value', VALUES)
def test_only_pending_is_open(value):
    assert AccessRequestStatus(value).is_open is (value == 'pending')


@pytest.mark.parametrize('target', CLOSED)
def test_pending_moves_to_a_closed_status(target):
    assert AccessRequestStatus.PENDING.can_move_to(AccessRequestStatus(target)) is True


@pytest.mark.parametrize('source, target', list(product(CLOSED, VALUES)))
def test_a_closed_status_does_not_move(source, target):
    assert AccessRequestStatus(source).can_move_to(AccessRequestStatus(target)) is False


@pytest.mark.parametrize('value', ['', 'open', None])
def test_other_values_are_refused(value):
    with pytest.raises(ValueError):
        AccessRequestStatus(value)
