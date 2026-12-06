"""Tests for cynthus.core.event.meal_plan_member_updated_event (MealPlanMemberUpdatedEvent)"""

import pytest
from pydantic import BaseModel, ValidationError

import cynthus.core.event as core_event
from cynthus.core.event import Event, EventAction, MealEvent, MealPlanMemberUpdatedEvent, UserEvent
from cynthus.core.event.meal_plan_member_updated_data import MealPlanMemberUpdatedData
from cynthus.core.event.meal_plan_member_updated_event import MealPlanMemberUpdatedEvent as Direct
from cynthus.core.resource import StorageLocation
from cynthus.core.system import Tenant, Workspace
from cynthus.core.user import User

_DATA = None


def _make(data):
    user = User(first_name='John', last_name='Doe', email='John.Doe@example.com')
    tenant = Tenant(name='T00001', owner=user, type='personal')
    workspace = Workspace(name='W00001', tenant=tenant, owner=user)
    resource = StorageLocation(name='Pantry', type='ambient', workspace=workspace)

    return MealPlanMemberUpdatedEvent(
        name='E0001', tenant=tenant, workspace=workspace, resource=resource, action=EventAction.UPDATED,
        data=data, user=user,
    )


def test_is_exported_from_the_package():
    assert Direct is MealPlanMemberUpdatedEvent
    assert core_event.MealPlanMemberUpdatedEvent is MealPlanMemberUpdatedEvent


def test_is_a_meal_event():
    assert issubclass(MealPlanMemberUpdatedEvent, MealEvent)
    assert issubclass(MealPlanMemberUpdatedEvent, UserEvent)
    assert issubclass(MealPlanMemberUpdatedEvent, Event)


def test_declares_its_data_model():
    assert MealPlanMemberUpdatedEvent.data_model is MealPlanMemberUpdatedData
    assert issubclass(MealPlanMemberUpdatedData, BaseModel)


def test_data_refuses_extra_fields():
    assert MealPlanMemberUpdatedData.model_config.get('extra') == 'forbid'

    with pytest.raises(ValidationError) as error:
        MealPlanMemberUpdatedData.model_validate({'not_a_field': 1})

    assert 'extra_forbidden' in {item['type'] for item in error.value.errors()}


def test_data_holds_no_names_or_emails():
    assert not any('email' in field or field.endswith('name') for field in MealPlanMemberUpdatedData.model_fields)


def test_ids_in_data_are_strings():
    for field, info in MealPlanMemberUpdatedData.model_fields.items():
        if field.endswith('_id') or field in ('granted_by', 'decided_by', 'created_by'):
            assert 'str' in str(info.annotation), field


def test_event_type_is_named_after_the_event():
    assert MealPlanMemberUpdatedEvent.model_construct().event_type == 'meal_plan_member_updated'


def test_empty_data_fails_at_creation():
    with pytest.raises(ValidationError):
        _make({})
