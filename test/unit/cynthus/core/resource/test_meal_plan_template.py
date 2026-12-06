"""MealPlanTemplate unit tests for the Cynthus project"""

from uuid import uuid4

import pytest
from pydantic import ValidationError

from cynthus.core.resource import (
    MealFrequency,
    MealPlanTemplate,
    PlanDuration,
    PlanVisibility,
    WorkspaceResource,
)
from cynthus.core.system import Tenant, Workspace
from cynthus.core.user import User


@pytest.fixture(scope='module')
def workspace():
    user = User(first_name='John', last_name='Doe', email='John.Doe@example.com')
    tenant = Tenant(name='T00001', owner=user, type='personal')

    return Workspace(name='W00001', tenant=tenant, owner=user)


def _template(workspace, **changes):
    owner = uuid4()
    values = {
        'name': 'Busy weeks', 'workspace': workspace, 'owner_id': owner, 'created_by': owner,
        'duration': PlanDuration(kind='custom', days=10), 'frequency': MealFrequency(kind='two_a_day'),
    }
    values.update(changes)

    return MealPlanTemplate(**values)


def test_is_a_workspace_resource(workspace):
    template = _template(workspace)

    assert isinstance(template, WorkspaceResource)
    assert template.duration.days == 10
    assert len(template.frequency.slots) == 2


def test_defaults(workspace):
    template = _template(workspace)

    assert template.visibility == PlanVisibility.WORKSPACE
    assert template.place_id is None


def test_place_and_visibility_may_be_set(workspace):
    place = uuid4()
    template = _template(workspace, place_id=place, visibility='private')

    assert (template.place_id, template.visibility) == (place, PlanVisibility.PRIVATE)


@pytest.mark.parametrize('field', ['start_date', 'end_date', 'recurrence', 'series_id', 'series_index', 'week_start'])
def test_has_no_date_or_recurrence_fields(field):
    assert field not in MealPlanTemplate.model_fields


@pytest.mark.parametrize('missing', ['owner_id', 'created_by', 'duration', 'frequency'])
def test_required_fields(workspace, missing):
    values = {
        'name': 'T', 'workspace': workspace, 'owner_id': uuid4(), 'created_by': uuid4(),
        'duration': PlanDuration(kind='week'), 'frequency': MealFrequency(kind='one_a_day'),
    }
    del values[missing]

    with pytest.raises(ValidationError):
        MealPlanTemplate(**values)
