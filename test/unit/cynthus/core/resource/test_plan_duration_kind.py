"""PlanDurationKind unit tests for the Cynthus project"""

import pytest

from cynthus.core.resource import PlanDurationKind


def test_values():
    assert [member.value for member in PlanDurationKind] == ['week', 'month', 'year', 'custom']


@pytest.mark.parametrize('value', ['week', 'month', 'year', 'custom'])
def test_is_a_string_enum(value):
    assert PlanDurationKind(value) == value
    assert isinstance(PlanDurationKind(value), str)


@pytest.mark.parametrize('value', ['', 'unknown', None, 1])
def test_other_values_are_refused(value):
    with pytest.raises(ValueError):
        PlanDurationKind(value)
