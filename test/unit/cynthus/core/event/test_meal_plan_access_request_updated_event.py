"""Tests for cynthus.core.event.meal_plan_access_request_updated_event (MealPlanAccessRequestUpdatedEvent)"""

import pytest
from pydantic import BaseModel, ValidationError

import cynthus.core.event as core_event
from cynthus.core.event import Event, EventAction, MealEvent, MealPlanAccessRequestUpdatedEvent, UserEvent
from cynthus.core.event.meal_plan_access_request_updated_data import MealPlanAccessRequestUpdatedData
from cynthus.core.event.meal_plan_access_request_updated_event import MealPlanAccessRequestUpdatedEvent as Direct
from cynthus.core.resource import StorageLocation
from cynthus.core.system import Tenant, Workspace
from cynthus.core.user import User

_DATA = None


def _make(data):
    user = User(first_name='John', last_name='Doe', email='John.Doe@example.com')
    tenant = Tenant(name='T00001', owner=user, type='personal')
    workspace = Workspace(name='W00001', tenant=tenant, owner=user)
    resource = StorageLocation(name='Pantry', type='ambient', workspace=workspace)

    return MealPlanAccessRequestUpdatedEvent(
        name='E0001', tenant=tenant, workspace=workspace, resource=resource, action=EventAction.UPDATED,
        data=data, user=user,
    )


def test_is_exported_from_the_package():
    assert Direct is MealPlanAccessRequestUpdatedEvent
    assert core_event.MealPlanAccessRequestUpdatedEvent is MealPlanAccessRequestUpdatedEvent


def test_is_a_meal_event():
    assert issubclass(MealPlanAccessRequestUpdatedEvent, MealEvent)
    assert issubclass(MealPlanAccessRequestUpdatedEvent, UserEvent)
    assert issubclass(MealPlanAccessRequestUpdatedEvent, Event)


def test_declares_its_data_model():
    assert MealPlanAccessRequestUpdatedEvent.data_model is MealPlanAccessRequestUpdatedData
    assert issubclass(MealPlanAccessRequestUpdatedData, BaseModel)


def test_data_refuses_extra_fields():
    assert MealPlanAccessRequestUpdatedData.model_config.get('extra') == 'forbid'

    with pytest.raises(ValidationError) as error:
        MealPlanAccessRequestUpdatedData.model_validate({'not_a_field': 1})

    assert 'extra_forbidden' in {item['type'] for item in error.value.errors()}


def test_data_holds_no_names_or_emails():
    assert not any('email' in field or field.endswith('name') for field in MealPlanAccessRequestUpdatedData.model_fields)


def test_ids_in_data_are_strings():
    for field, info in MealPlanAccessRequestUpdatedData.model_fields.items():
        if field.endswith('_id') or field in ('granted_by', 'decided_by', 'created_by'):
            assert 'str' in str(info.annotation), field


def test_event_type_is_named_after_the_event():
    assert MealPlanAccessRequestUpdatedEvent.model_construct().event_type == 'meal_plan_access_request_updated'


def test_empty_data_fails_at_creation():
    with pytest.raises(ValidationError):
        _make({})
