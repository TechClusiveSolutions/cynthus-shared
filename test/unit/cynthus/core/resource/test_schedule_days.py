"""ScheduleDays unit tests for the Cynthus project (AC4, AC5)"""

import pytest
from pydantic import ValidationError

from cynthus.core.resource import InvalidScheduleDays, PlanCadence, ScheduleDays, YearlyDate

XMAS = {'month': 12, 'day': 25}


def test_defaults():
    days = ScheduleDays()

    assert (days.weekdays, days.yearly_dates, days.rule) == ((), (), None)


def test_values_are_sorted():
    days = ScheduleDays(weekdays=[6, 0, 3], yearly_dates=[XMAS, {'month': 2, 'day': 29}, {'month': 2, 'day': 1}])

    assert days.weekdays == (0, 3, 6)
    assert [(d.month, d.day) for d in days.yearly_dates] == [(2, 1), (2, 29), (12, 25)]
    assert all(isinstance(d, YearlyDate) for d in days.yearly_dates)


@pytest.mark.parametrize('rule', ['x', 'x' * 200])
def test_rule_length_bounds_are_accepted(rule):
    assert ScheduleDays(rule=rule).rule == rule


@pytest.mark.parametrize('values', [
    {'weekdays': [-1]},
    {'weekdays': [7]},
    {'weekdays': [0, 0]},
    {'yearly_dates': [{'month': 13, 'day': 1}]},
    {'yearly_dates': [{'month': 4, 'day': 31}]},
    {'yearly_dates': [{'month': 2, 'day': 30}]},
    {'yearly_dates': [XMAS, XMAS]},
    {'rule': ''},
    {'rule': '   '},
    {'rule': 'x' * 201},
], ids=['below', 'above', 'weekday-repeat', 'month-13', 'april-31', 'feb-30', 'date-repeat', 'empty', 'blank', 'long'])
def test_bad_values_are_refused(values):
    with pytest.raises(ValidationError) as raised:
        ScheduleDays(**values)

    assert isinstance(raised.value.errors()[0]['ctx']['error'], InvalidScheduleDays)


@pytest.mark.parametrize('values', [{'weekdays': None}, {'weekdays': ['monday']}, {'yearly_dates': None}, {'rule': 5}])
def test_wrong_types_are_refused(values):
    with pytest.raises(ValueError):
        ScheduleDays(**values)


def test_is_frozen():
    with pytest.raises(ValidationError):
        ScheduleDays().rule = 'x'


def test_a_dump_rebuilds():
    days = ScheduleDays(weekdays=[1], yearly_dates=[XMAS], rule='r')

    assert ScheduleDays.model_validate(days.model_dump(mode='json')) == days


@pytest.mark.parametrize('cadence, values, accepted', [
    ('daily', {}, True),
    ('daily', {'weekdays': [0]}, True),
    ('daily', {'weekdays': list(range(7))}, True),
    ('daily', {'yearly_dates': [XMAS]}, False),
    ('daily', {'rule': 'r'}, False),
    ('weekly', {'weekdays': [0]}, True),
    ('weekly', {'weekdays': list(range(7))}, True),
    ('weekly', {}, False),
    ('weekly', {'weekdays': [0], 'yearly_dates': [XMAS]}, False),
    ('weekly', {'weekdays': [0], 'rule': 'r'}, False),
    ('yearly', {'yearly_dates': [XMAS]}, True),
    ('yearly', {'yearly_dates': [XMAS, {'month': 1, 'day': 1}]}, True),
    ('yearly', {}, False),
    ('yearly', {'yearly_dates': [XMAS], 'weekdays': [0]}, False),
    ('yearly', {'yearly_dates': [XMAS], 'rule': 'r'}, False),
    ('custom', {'rule': 'r'}, True),
    ('custom', {}, False),
    ('custom', {'rule': 'r', 'weekdays': [0]}, False),
    ('custom', {'rule': 'r', 'yearly_dates': [XMAS]}, False),
])
def test_validate_for(cadence, values, accepted):
    days = ScheduleDays(**values)

    if accepted:
        days.validate_for(PlanCadence(cadence))
    else:
        with pytest.raises(InvalidScheduleDays):
            days.validate_for(PlanCadence(cadence))
