"""PlanRecurrence unit tests for the Cynthus project (AC4)"""

from datetime import date

import pytest
from pydantic import ValidationError

from cynthus.core.resource import InvalidRecurrence, PlanRecurrence, RecurrenceKind

START = date(2026, 12, 7)


def _refused(**fields):
    """A bad recurrence is refused either when it is built or by validate_for"""

    try:
        recurrence = PlanRecurrence(**fields)
    except ValidationError as error:
        first = error.errors()[0]
        assert first['type'] == 'value_error'
        assert isinstance(first['ctx']['error'], InvalidRecurrence)
        return

    with pytest.raises(InvalidRecurrence):
        recurrence.validate_for(START)


@pytest.mark.parametrize('fields', [
    {'kind': 'repeat'},
    {'kind': 'repeat', 'until': date(2027, 1, 1), 'count': 3},
    {'kind': 'repeat', 'count': 0},
    {'kind': 'repeat', 'count': 101},
    {'kind': 'repeat', 'count': -1},
    {'kind': 'none', 'count': 1},
    {'kind': 'none', 'until': date(2027, 1, 1)},
    {'kind': 'none', 'until': date(2027, 1, 1), 'count': 1},
], ids=['neither', 'both', 'count-0', 'count-101', 'count-negative', 'none-count', 'none-until', 'none-both'])
def test_bad_recurrences_are_refused(fields):
    _refused(**fields)


def test_until_before_the_start_is_refused():
    with pytest.raises(InvalidRecurrence):
        PlanRecurrence(kind='repeat', until=date(2026, 12, 6)).validate_for(START)


@pytest.mark.parametrize('until', [START, date(2027, 6, 1)])
def test_until_on_or_after_the_start_is_accepted(until):
    PlanRecurrence(kind='repeat', until=until).validate_for(START)


@pytest.mark.parametrize('count', [1, 100])
def test_count_bounds_are_accepted(count):
    recurrence = PlanRecurrence(kind='repeat', count=count)

    recurrence.validate_for(START)
    assert recurrence.count == count
    assert recurrence.until is None


def test_none_with_neither_field_is_accepted():
    recurrence = PlanRecurrence(kind='none')

    recurrence.validate_for(START)
    assert recurrence.kind == RecurrenceKind.NONE
    assert (recurrence.until, recurrence.count) == (None, None)


def test_invalid_recurrence_is_a_value_error():
    assert issubclass(InvalidRecurrence, ValueError)


@pytest.mark.parametrize('kind', ['', 'daily', None])
def test_unknown_kinds_are_refused(kind):
    with pytest.raises(ValidationError):
        PlanRecurrence(kind=kind)


def test_is_frozen():
    with pytest.raises(ValidationError):
        PlanRecurrence(kind='none').count = 3
