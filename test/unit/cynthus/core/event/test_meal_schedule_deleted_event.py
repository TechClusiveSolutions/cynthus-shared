"""Tests for cynthus.core.event.meal_schedule_deleted_event (MealScheduleDeletedEvent) and its data (AC11)"""

from uuid import UUID

import pytest
from pydantic import BaseModel, ValidationError

import cynthus.core.event as core_event
from cynthus.core.event import (
    Event,
    EventAction,
    MealEvent,
    MealScheduleDeletedData,
    MealScheduleDeletedEvent,
    UserEvent,
)
from cynthus.core.test.factory import MealScheduleDeletedEventFactory


def test_is_exported_from_the_package():
    assert core_event.MealScheduleDeletedEvent is MealScheduleDeletedEvent
    assert core_event.MealScheduleDeletedData is MealScheduleDeletedData


def test_is_a_meal_event():
    assert issubclass(MealScheduleDeletedEvent, MealEvent)
    assert issubclass(MealScheduleDeletedEvent, UserEvent)
    assert issubclass(MealScheduleDeletedEvent, Event)


def test_declares_its_data_model():
    assert MealScheduleDeletedEvent.data_model is MealScheduleDeletedData
    assert issubclass(MealScheduleDeletedData, BaseModel)


def test_the_factory_builds_it():
    built = MealScheduleDeletedEventFactory()

    assert type(built) is MealScheduleDeletedEvent
    assert built.event_type == 'meal_schedule_deleted'
    assert built.action is EventAction.DELETED


def test_it_round_trips_through_its_data():
    built = MealScheduleDeletedEventFactory()
    parsed = built.parsed_data(MealScheduleDeletedData)

    assert MealScheduleDeletedData.model_validate(parsed.model_dump(mode='json')) == parsed
    assert parsed.model_dump(mode='json', exclude_unset=True) == built.data


@pytest.mark.parametrize('field', ['schedule_id', 'plan_id'])
def test_ids_in_data_are_strings(field):
    value = MealScheduleDeletedEventFactory().data[field]

    assert isinstance(value, str)
    assert UUID(value)


def test_data_holds_no_names_or_emails():
    assert not any('email' in field or field.endswith('name') for field in MealScheduleDeletedData.model_fields)


def test_data_refuses_extra_fields():
    assert MealScheduleDeletedData.model_config.get('extra') == 'forbid'

    with pytest.raises(ValidationError) as error:
        MealScheduleDeletedData.model_validate({**MealScheduleDeletedEventFactory().data, 'not_a_field': 1})

    assert {item['type'] for item in error.value.errors()} == {'extra_forbidden'}


def test_an_extra_field_fails_at_creation():
    with pytest.raises(ValidationError):
        MealScheduleDeletedEventFactory(data={**MealScheduleDeletedEventFactory().data, 'not_a_field': 1})


@pytest.mark.parametrize('missing', ['schedule_id', 'plan_id'])
def test_a_missing_data_field_fails_at_creation(missing):
    values = dict(MealScheduleDeletedEventFactory().data)
    del values[missing]

    with pytest.raises(ValidationError, match=missing):
        MealScheduleDeletedEventFactory(data=values)


def test_empty_data_is_refused():
    with pytest.raises(ValidationError):
        MealScheduleDeletedEventFactory(data={})
