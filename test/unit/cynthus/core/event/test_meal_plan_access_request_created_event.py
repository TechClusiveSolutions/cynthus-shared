"""Tests for cynthus.core.event.meal_plan_access_request_created_event (MealPlanAccessRequestCreatedEvent)"""

import pytest
from pydantic import BaseModel, ValidationError

import cynthus.core.event as core_event
from cynthus.core.event import Event, EventAction, MealEvent, MealPlanAccessRequestCreatedEvent, UserEvent
from cynthus.core.event.meal_plan_access_request_created_data import MealPlanAccessRequestCreatedData
from cynthus.core.event.meal_plan_access_request_created_event import MealPlanAccessRequestCreatedEvent as Direct
from cynthus.core.resource import StorageLocation
from cynthus.core.system import Tenant, Workspace
from cynthus.core.user import User

_DATA = None


def _make(data):
    user = User(first_name='John', last_name='Doe', email='John.Doe@example.com')
    tenant = Tenant(name='T00001', owner=user, type='personal')
    workspace = Workspace(name='W00001', tenant=tenant, owner=user)
    resource = StorageLocation(name='Pantry', type='ambient', workspace=workspace)

    return MealPlanAccessRequestCreatedEvent(
        name='E0001', tenant=tenant, workspace=workspace, resource=resource, action=EventAction.CREATED,
        data=data, user=user,
    )


def test_is_exported_from_the_package():
    assert Direct is MealPlanAccessRequestCreatedEvent
    assert core_event.MealPlanAccessRequestCreatedEvent is MealPlanAccessRequestCreatedEvent


def test_is_a_meal_event():
    assert issubclass(MealPlanAccessRequestCreatedEvent, MealEvent)
    assert issubclass(MealPlanAccessRequestCreatedEvent, UserEvent)
    assert issubclass(MealPlanAccessRequestCreatedEvent, Event)


def test_declares_its_data_model():
    assert MealPlanAccessRequestCreatedEvent.data_model is MealPlanAccessRequestCreatedData
    assert issubclass(MealPlanAccessRequestCreatedData, BaseModel)


def test_data_refuses_extra_fields():
    assert MealPlanAccessRequestCreatedData.model_config.get('extra') == 'forbid'

    with pytest.raises(ValidationError) as error:
        MealPlanAccessRequestCreatedData.model_validate({'not_a_field': 1})

    assert 'extra_forbidden' in {item['type'] for item in error.value.errors()}


def test_data_holds_no_names_or_emails():
    assert not any('email' in field or field.endswith('name') for field in MealPlanAccessRequestCreatedData.model_fields)


def test_ids_in_data_are_strings():
    for field, info in MealPlanAccessRequestCreatedData.model_fields.items():
        if field.endswith('_id') or field in ('granted_by', 'decided_by', 'created_by'):
            assert 'str' in str(info.annotation), field


def test_event_type_is_named_after_the_event():
    assert MealPlanAccessRequestCreatedEvent.model_construct().event_type == 'meal_plan_access_request_created'


def test_empty_data_fails_at_creation():
    with pytest.raises(ValidationError):
        _make({})
