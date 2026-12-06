"""MealPlanFeature unit tests for the Cynthus project"""

import pytest

from cynthus.core.resource import MealPlanFeature


def test_values():
    assert [member.value for member in MealPlanFeature] == ['custom_duration', 'custom_interval']


@pytest.mark.parametrize('value', ['custom_duration', 'custom_interval'])
def test_is_a_string_enum(value):
    assert MealPlanFeature(value) == value
    assert isinstance(MealPlanFeature(value), str)


@pytest.mark.parametrize('value', ['', 'unknown', None, 1])
def test_other_values_are_refused(value):
    with pytest.raises(ValueError):
        MealPlanFeature(value)
