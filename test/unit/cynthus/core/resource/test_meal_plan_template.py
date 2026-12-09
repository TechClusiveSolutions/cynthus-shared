"""MealPlanTemplate unit tests for the Cynthus project (AC10)"""

from uuid import uuid4

import pytest
from pydantic import ValidationError

from cynthus.core.resource import (
    InvalidScheduleDays,
    MealFrequency,
    MealPlanTemplate,
    MealScheduleTemplate,
    PlanCadence,
    PlanVisibility,
    ScheduleDays,
    WorkspaceResource,
)
from cynthus.core.system import Tenant, Workspace
from cynthus.core.user import User


@pytest.fixture(scope='module')
def workspace():
    user = User(first_name='John', last_name='Doe', email='John.Doe@example.com')
    tenant = Tenant(name='T00001', owner=user, type='personal')

    return Workspace(name='W00001', tenant=tenant, owner=user)


def _shape(position=1, **days):
    return MealScheduleTemplate(
        name=f'S{position}', configuration=MealFrequency(kind='two_a_day'), days=ScheduleDays(**days),
        position=position)


def _values(workspace, **changes):
    owner = uuid4()
    values = {
        'name': 'Busy weeks', 'workspace': workspace, 'owner_id': owner, 'created_by': owner,
        'cadence': PlanCadence.WEEKLY, 'span_days': 14, 'schedules': (_shape(weekdays=[0]),),
    }
    values.update(changes)

    return values


def test_is_a_workspace_resource(workspace):
    template = MealPlanTemplate(**_values(workspace))

    assert isinstance(template, WorkspaceResource)
    assert (template.cadence, template.span_days, len(template.schedules)) == (PlanCadence.WEEKLY, 14, 1)
    assert template.visibility == PlanVisibility.WORKSPACE


def test_private_visibility_and_one_day_span(workspace):
    template = MealPlanTemplate(**_values(workspace, visibility='private', span_days=1))

    assert (template.visibility, template.span_days) == (PlanVisibility.PRIVATE, 1)


@pytest.mark.parametrize('field', ['start_date', 'end_date', 'attendee_ids', 'place_id', 'duration', 'frequency'])
def test_has_no_dates_attendees_or_place(field):
    assert field not in MealPlanTemplate.model_fields


@pytest.mark.parametrize('missing', ['name', 'owner_id', 'created_by', 'cadence', 'span_days', 'schedules'])
def test_required_fields(workspace, missing):
    values = _values(workspace)
    del values[missing]

    with pytest.raises(ValidationError):
        MealPlanTemplate(**values)


@pytest.mark.parametrize('changes', [
    {'schedules': ()}, {'schedules': None}, {'span_days': 0}, {'span_days': -1}, {'span_days': None},
    {'cadence': 'monthly'}, {'cadence': None}, {'name': ''}, {'name': 'x' * 101},
])
def test_bad_values_are_refused(workspace, changes):
    with pytest.raises(ValidationError):
        MealPlanTemplate(**_values(workspace, **changes))


@pytest.mark.parametrize('cadence, days', [
    ('weekly', {}),
    ('daily', {'rule': 'r'}),
    ('yearly', {'weekdays': [0]}),
    ('custom', {'weekdays': [0]}),
])
def test_a_schedule_that_does_not_fit_the_cadence_is_refused(workspace, cadence, days):
    with pytest.raises(ValidationError) as raised:
        MealPlanTemplate(**_values(workspace, cadence=cadence, schedules=(_shape(**days),)))

    assert isinstance(raised.value.errors()[0]['ctx']['error'], InvalidScheduleDays)


def test_every_schedule_is_checked(workspace):
    with pytest.raises(ValidationError) as raised:
        MealPlanTemplate(**_values(workspace, schedules=(_shape(1, weekdays=[0]), _shape(2))))

    assert isinstance(raised.value.errors()[0]['ctx']['error'], InvalidScheduleDays)


def test_a_dump_rebuilds(workspace):
    template = MealPlanTemplate(**_values(workspace))
    dumped = template.model_dump(mode='json')

    assert MealPlanTemplate.model_validate(dumped).model_dump(mode='json') == dumped
