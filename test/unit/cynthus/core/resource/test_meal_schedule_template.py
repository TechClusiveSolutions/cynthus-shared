"""MealScheduleTemplate unit tests for the Cynthus project"""

import pytest
from pydantic import ValidationError

from cynthus.core.resource import MealFrequency, MealScheduleTemplate, ScheduleDays


def _values(**changes):
    values = {
        'name': 'Dinners', 'configuration': MealFrequency(kind='one_a_day'),
        'days': ScheduleDays(weekdays=[0]), 'position': 1,
    }
    values.update(changes)

    return values


def test_holds_the_shape_of_a_schedule():
    template = MealScheduleTemplate(**_values())

    assert (template.name, template.position, template.days.weekdays) == ('Dinners', 1, (0,))


@pytest.mark.parametrize('field', ['plan_id', 'attendee_ids', 'place_id'])
def test_has_no_people_place_or_plan(field):
    assert field not in MealScheduleTemplate.model_fields


@pytest.mark.parametrize('missing', ['name', 'configuration', 'days', 'position'])
def test_required_fields(missing):
    values = _values()
    del values[missing]

    with pytest.raises(ValidationError):
        MealScheduleTemplate(**values)


@pytest.mark.parametrize('field', ['name', 'configuration', 'days', 'position'])
def test_none_is_refused(field):
    with pytest.raises(ValidationError):
        MealScheduleTemplate(**_values(**{field: None}))


def test_is_frozen():
    with pytest.raises(ValidationError):
        MealScheduleTemplate(**_values()).position = 2


def test_a_dump_rebuilds():
    template = MealScheduleTemplate(**_values())

    assert MealScheduleTemplate.model_validate(template.model_dump(mode='json')) == template
