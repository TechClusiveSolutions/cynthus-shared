"""Tests for cynthus.core.event.meal_plan_updated_event (MealPlanUpdatedEvent)"""

import pytest
from pydantic import BaseModel, ValidationError

import cynthus.core.event as core_event
from cynthus.core.event import Event, EventAction, MealEvent, MealPlanUpdatedEvent, UserEvent
from cynthus.core.event.meal_plan_updated_data import MealPlanUpdatedData
from cynthus.core.event.meal_plan_updated_event import MealPlanUpdatedEvent as Direct
from cynthus.core.resource import StorageLocation
from cynthus.core.system import Tenant, Workspace
from cynthus.core.user import User

_DATA = {'plan_id': 'p-1', 'updated_fields': ['name']}


def _make(data):
    user = User(first_name='John', last_name='Doe', email='John.Doe@example.com')
    tenant = Tenant(name='T00001', owner=user, type='personal')
    workspace = Workspace(name='W00001', tenant=tenant, owner=user)
    resource = StorageLocation(name='Pantry', type='ambient', workspace=workspace)

    return MealPlanUpdatedEvent(
        name='E0001', tenant=tenant, workspace=workspace, resource=resource, action=EventAction.UPDATED,
        data=data, user=user,
    )


def test_is_exported_from_the_package():
    assert Direct is MealPlanUpdatedEvent
    assert core_event.MealPlanUpdatedEvent is MealPlanUpdatedEvent


def test_is_a_meal_event():
    assert issubclass(MealPlanUpdatedEvent, MealEvent)
    assert issubclass(MealPlanUpdatedEvent, UserEvent)
    assert issubclass(MealPlanUpdatedEvent, Event)


def test_declares_its_data_model():
    assert MealPlanUpdatedEvent.data_model is MealPlanUpdatedData
    assert issubclass(MealPlanUpdatedData, BaseModel)


def test_data_refuses_extra_fields():
    assert MealPlanUpdatedData.model_config.get('extra') == 'forbid'

    with pytest.raises(ValidationError) as error:
        MealPlanUpdatedData.model_validate({'not_a_field': 1})

    assert 'extra_forbidden' in {item['type'] for item in error.value.errors()}


def test_data_holds_no_names_or_emails():
    assert not any('email' in field or field.endswith('name') for field in MealPlanUpdatedData.model_fields)


def test_ids_in_data_are_strings():
    for field, info in MealPlanUpdatedData.model_fields.items():
        if field.endswith('_id') or field in ('granted_by', 'decided_by', 'created_by'):
            assert 'str' in str(info.annotation), field


def test_can_be_instantiated_and_names_its_type():
    event = _make(dict(_DATA))

    assert event.event_type == 'meal_plan_updated'
    assert event.data['plan_id'] == 'p-1'


def test_data_with_an_extra_field_fails_at_creation():
    with pytest.raises(ValidationError):
        _make({**_DATA, 'not_a_field': 1})


@pytest.mark.parametrize('missing', list(_DATA))
def test_missing_data_field_fails_at_creation(missing):
    with pytest.raises(ValidationError, match=missing):
        _make({key: value for key, value in _DATA.items() if key != missing})


def test_schema_2_fields_are_optional_and_present():
    fields = MealPlanUpdatedData.model_fields

    for field in ('workspace_id', 'owner_id', 'created_by', 'visibility'):
        assert field in fields
        assert fields[field].is_required() is False


def test_visibility_must_be_a_plan_visibility():
    with pytest.raises(ValidationError):
        _make({**_DATA, 'visibility': 'public'})


def test_data_carries_the_cadence_and_not_the_old_fields():
    fields = MealPlanUpdatedData.model_fields

    assert {'cadence', 'cycle_count'} <= set(fields)
    assert not {'frequency', 'series_id'} & set(fields)


@pytest.mark.parametrize('cadence, cycle_count', [('weekly', 8), ('custom', None)])
def test_cadence_and_cycle_count_are_kept(cadence, cycle_count):
    event = _make({**_DATA, 'cadence': cadence, 'cycle_count': cycle_count})
    parsed = event.parsed_data(MealPlanUpdatedData)

    assert (parsed.cadence, parsed.cycle_count) == (cadence, cycle_count)


@pytest.mark.parametrize('extra', [
    {'frequency': {'kind': 'one_a_day'}}, {'series_id': 's-1'}, {'cadence': 5}, {'cycle_count': 'many'},
])
def test_old_fields_and_wrong_types_are_refused(extra):
    with pytest.raises(ValidationError):
        _make({**_DATA, **extra})


def test_data_has_no_horizon_and_carries_the_schedule_count():
    fields = MealPlanUpdatedData.model_fields

    assert 'horizon' not in fields
    assert 'schedule_count' in fields


def test_a_horizon_is_refused():
    with pytest.raises(ValidationError):
        _make({**_DATA, 'horizon': 'week'})


@pytest.mark.parametrize('count', [0, 3])
def test_the_schedule_count_is_kept(count):
    parsed = _make({**_DATA, 'schedule_count': count}).parsed_data(MealPlanUpdatedData)

    assert parsed.schedule_count == count


@pytest.mark.parametrize('count', [-1, 'two'])
def test_a_bad_schedule_count_is_refused(count):
    with pytest.raises(ValidationError):
        _make({**_DATA, 'schedule_count': count})


def test_a_cycle_count_of_zero_is_refused():
    if 'cycle_count' not in MealPlanUpdatedData.model_fields:
        pytest.skip('this data model has no cycle_count')

    with pytest.raises(ValidationError, match='cycle_count'):
        _make({**_DATA, 'cycle_count': 0})
