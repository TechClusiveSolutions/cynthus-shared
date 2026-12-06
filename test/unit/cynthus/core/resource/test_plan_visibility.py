"""PlanVisibility unit tests for the Cynthus project"""

import pytest

from cynthus.core.resource import PlanVisibility


def test_values():
    assert [member.value for member in PlanVisibility] == ['workspace', 'private']


@pytest.mark.parametrize('value', ['workspace', 'private'])
def test_is_a_string_enum(value):
    assert PlanVisibility(value) == value
    assert isinstance(PlanVisibility(value), str)


@pytest.mark.parametrize('value', ['', 'unknown', None, 1])
def test_other_values_are_refused(value):
    with pytest.raises(ValueError):
        PlanVisibility(value)


def test_values_equal_the_messaging_plan_visibility_names():
    from typing import get_args

    from cynthus.messaging.component.meal.payload.part.plan_role import PlanVisibilityName

    assert [member.value for member in PlanVisibility] == list(get_args(PlanVisibilityName))
