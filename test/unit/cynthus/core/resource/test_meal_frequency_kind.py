"""MealFrequencyKind unit tests for the Cynthus project"""

import pytest

from cynthus.core.resource import MealFrequencyKind


def test_values():
    assert sorted(member.value for member in MealFrequencyKind) == sorted(
        ['breakfast_only', 'lunch_only', 'one_a_day', 'two_a_day', 'breakfast_and_dinner', 'three_a_day',
         'three_and_snacks', 'custom'])


@pytest.mark.parametrize('value', ['breakfast_only', 'lunch_only', 'one_a_day', 'two_a_day', 'breakfast_and_dinner', 'three_a_day', 'three_and_snacks', 'custom'])
def test_is_a_string_enum(value):
    assert MealFrequencyKind(value) == value
    assert isinstance(MealFrequencyKind(value), str)


@pytest.mark.parametrize('value', ['', 'unknown', None, 1])
def test_other_values_are_refused(value):
    with pytest.raises(ValueError):
        MealFrequencyKind(value)
