"""RecurrenceKind unit tests for the Cynthus project"""

import pytest

from cynthus.core.resource import RecurrenceKind


def test_values():
    assert [member.value for member in RecurrenceKind] == ['none', 'repeat']


@pytest.mark.parametrize('value', ['none', 'repeat'])
def test_is_a_string_enum(value):
    assert RecurrenceKind(value) == value
    assert isinstance(RecurrenceKind(value), str)


@pytest.mark.parametrize('value', ['', 'unknown', None, 1])
def test_other_values_are_refused(value):
    with pytest.raises(ValueError):
        RecurrenceKind(value)
