"""MealScheduleConfiguration unit tests for the Cynthus project (AC7)"""

import pytest
from pydantic import ValidationError

from cynthus.core.resource import (
    STANDARD_CONFIGURATIONS,
    MealFrequencyKind,
    MealPlanFeature,
    MealScheduleConfiguration,
    MealSlot,
    configuration_for,
)
from cynthus.core.resource.meal_frequency import predefined_slots

STANDARD = [
    ('breakfast_only', 'Breakfast only'),
    ('lunch_only', 'Lunch only'),
    ('one_a_day', 'One meal a day'),
    ('two_a_day', 'Two meals a day'),
    ('breakfast_and_dinner', 'Breakfast and dinner'),
    ('three_a_day', 'Three meals a day'),
    ('three_and_snacks', 'Three meals and snacks'),
]


def test_the_standard_configurations_in_order():
    assert [(c.kind.value, c.name) for c in STANDARD_CONFIGURATIONS] == STANDARD


@pytest.mark.parametrize('kind, name', STANDARD)
def test_a_standard_configuration_has_the_predefined_slots_and_no_feature(kind, name):
    configuration = configuration_for(MealFrequencyKind(kind))

    assert (configuration.kind.value, configuration.name) == (kind, name)
    assert configuration.slots == predefined_slots(configuration.kind)
    assert configuration.required_feature is None


def test_configuration_for_custom_is_none():
    assert configuration_for(MealFrequencyKind.CUSTOM) is None


def test_a_custom_configuration_needs_custom_schedule():
    configuration = MealScheduleConfiguration(
        kind=MealFrequencyKind.CUSTOM, name='Mine', slots=(MealSlot(label='Brunch', position=1),))

    assert configuration.required_feature is MealPlanFeature.CUSTOM_SCHEDULE


def test_is_frozen():
    with pytest.raises(ValidationError):
        STANDARD_CONFIGURATIONS[0].name = 'x'


@pytest.mark.parametrize('missing', ['kind', 'name', 'slots'])
def test_required_fields(missing):
    values = {'kind': 'custom', 'name': 'Mine', 'slots': (MealSlot(label='Brunch', position=1),)}
    del values[missing]

    with pytest.raises(ValidationError):
        MealScheduleConfiguration(**values)


def test_an_unknown_kind_is_refused():
    with pytest.raises(ValidationError):
        MealScheduleConfiguration(kind='brunch', name='x', slots=())
