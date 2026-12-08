"""Tests for cynthus.core.event.meal_schedule_created_event (MealScheduleCreatedEvent) and its data (AC11)"""

from uuid import UUID

import pytest
from pydantic import BaseModel, ValidationError

import cynthus.core.event as core_event
from cynthus.core.event import (
    Event,
    EventAction,
    MealEvent,
    MealScheduleCreatedData,
    MealScheduleCreatedEvent,
    UserEvent,
)
from cynthus.core.test.factory import MealScheduleCreatedEventFactory


def test_is_exported_from_the_package():
    assert core_event.MealScheduleCreatedEvent is MealScheduleCreatedEvent
    assert core_event.MealScheduleCreatedData is MealScheduleCreatedData


def test_is_a_meal_event():
    assert issubclass(MealScheduleCreatedEvent, MealEvent)
    assert issubclass(MealScheduleCreatedEvent, UserEvent)
    assert issubclass(MealScheduleCreatedEvent, Event)


def test_declares_its_data_model():
    assert MealScheduleCreatedEvent.data_model is MealScheduleCreatedData
    assert issubclass(MealScheduleCreatedData, BaseModel)


def test_the_factory_builds_it():
    built = MealScheduleCreatedEventFactory()

    assert type(built) is MealScheduleCreatedEvent
    assert built.event_type == 'meal_schedule_created'
    assert built.action is EventAction.CREATED


def test_it_round_trips_through_its_data():
    built = MealScheduleCreatedEventFactory()
    parsed = built.parsed_data(MealScheduleCreatedData)

    assert MealScheduleCreatedData.model_validate(parsed.model_dump(mode='json')) == parsed
    assert parsed.model_dump(mode='json', exclude_unset=True) == built.data


@pytest.mark.parametrize('field', ['schedule_id', 'plan_id'])
def test_ids_in_data_are_strings(field):
    value = MealScheduleCreatedEventFactory().data[field]

    assert isinstance(value, str)
    assert UUID(value)


def test_data_holds_no_names_or_emails():
    assert not any('email' in field or field.endswith('name') for field in MealScheduleCreatedData.model_fields)


def test_data_refuses_extra_fields():
    assert MealScheduleCreatedData.model_config.get('extra') == 'forbid'

    with pytest.raises(ValidationError) as error:
        MealScheduleCreatedData.model_validate({**MealScheduleCreatedEventFactory().data, 'not_a_field': 1})

    assert {item['type'] for item in error.value.errors()} == {'extra_forbidden'}


def test_an_extra_field_fails_at_creation():
    with pytest.raises(ValidationError):
        MealScheduleCreatedEventFactory(data={**MealScheduleCreatedEventFactory().data, 'not_a_field': 1})


@pytest.mark.parametrize('missing', ['schedule_id', 'plan_id'])
def test_a_missing_data_field_fails_at_creation(missing):
    values = dict(MealScheduleCreatedEventFactory().data)
    del values[missing]

    with pytest.raises(ValidationError, match=missing):
        MealScheduleCreatedEventFactory(data=values)


def test_empty_data_is_refused():
    with pytest.raises(ValidationError):
        MealScheduleCreatedEventFactory(data={})
