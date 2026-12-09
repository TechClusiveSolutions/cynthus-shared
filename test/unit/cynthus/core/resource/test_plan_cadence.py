"""PlanCadence unit tests for the Cynthus project (AC1)"""

from datetime import date

import pytest

import cynthus.core.resource as resource
from cynthus.core.resource import InvalidPlanCadence, MealPlanFeature, PlanCadence


def test_values():
    assert [member.value for member in PlanCadence] == ['daily', 'weekly', 'yearly', 'custom']


@pytest.mark.parametrize('value', ['daily', 'weekly', 'yearly', 'custom'])
def test_is_a_string_enum(value):
    assert PlanCadence(value) == value
    assert isinstance(PlanCadence(value), str)


@pytest.mark.parametrize('value', ['', 'monthly', None, 1])
def test_other_values_are_refused(value):
    with pytest.raises(ValueError):
        PlanCadence(value)


@pytest.mark.parametrize('cadence', list(PlanCadence))
def test_only_custom_is_advanced_and_needs_a_feature(cadence):
    custom = cadence is PlanCadence.CUSTOM

    assert cadence.is_advanced is custom
    assert cadence.required_feature == (MealPlanFeature.CUSTOM_CADENCE if custom else None)


@pytest.mark.parametrize('cadence, start, end, expected', [
    ('daily', date(2027, 1, 1), date(2027, 12, 31), 365),
    ('daily', date(2028, 1, 1), date(2028, 12, 31), 366),
    ('daily', date(2027, 1, 1), date(2027, 1, 1), 1),
    ('weekly', date(2027, 4, 6), date(2027, 5, 31), 8),
    ('weekly', date(2027, 4, 6), date(2027, 4, 6), 1),
    ('weekly', date(2027, 4, 6), date(2027, 4, 12), 1),
    ('weekly', date(2027, 4, 6), date(2027, 4, 13), 2),
    ('yearly', date(2027, 1, 1), date(2027, 1, 1), 1),
    ('yearly', date(2027, 1, 1), date(2027, 12, 31), 1),
    ('yearly', date(2027, 1, 1), date(2028, 1, 1), 2),
    ('yearly', date(2028, 2, 29), date(2029, 2, 27), 1),
    ('yearly', date(2028, 2, 29), date(2029, 2, 28), 2),
    ('yearly', date(2028, 2, 29), date(2031, 2, 27), 3),
    ('yearly', date(2028, 2, 29), date(2031, 2, 28), 4),
    # 2032 is a leap year, so its anniversary is 29 February (AC1)
    ('yearly', date(2028, 2, 29), date(2032, 2, 28), 4),
    ('yearly', date(2028, 2, 29), date(2032, 2, 29), 5),
    ('daily', date(9999, 12, 31), date(9999, 12, 31), 1),
    ('weekly', date(9999, 12, 31), date(9999, 12, 31), 1),
    ('yearly', date(9999, 12, 31), date(9999, 12, 31), 1),
    ('yearly', date(9998, 12, 31), date(9999, 12, 31), 2),
])
def test_cycles(cadence, start, end, expected):
    assert PlanCadence(cadence).cycles(start, end) == expected


def test_a_custom_cadence_has_no_cycle_count():
    assert PlanCadence.CUSTOM.cycles(date(2027, 1, 1), date(2027, 12, 31)) is None


@pytest.mark.parametrize('cadence', list(PlanCadence))
def test_an_end_before_the_start_is_refused(cadence):
    with pytest.raises(InvalidPlanCadence):
        cadence.cycles(date(2027, 1, 2), date(2027, 1, 1))


@pytest.mark.parametrize('name', ['PlanDuration', 'PlanDurationKind', 'InvalidPlanDuration', 'PlanRecurrence'])
def test_the_replaced_classes_are_gone(name):
    assert not hasattr(resource, name)
