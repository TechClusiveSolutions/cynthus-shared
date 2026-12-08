"""Tests for cynthus.core.event.meal_schedule_updated_event (MealScheduleUpdatedEvent) and its data (AC11)"""

from uuid import UUID

import pytest
from pydantic import BaseModel, ValidationError

import cynthus.core.event as core_event
from cynthus.core.event import (
    Event,
    EventAction,
    MealEvent,
    MealScheduleUpdatedData,
    MealScheduleUpdatedEvent,
    UserEvent,
)
from cynthus.core.test.factory import MealScheduleUpdatedEventFactory


def test_is_exported_from_the_package():
    assert core_event.MealScheduleUpdatedEvent is MealScheduleUpdatedEvent
    assert core_event.MealScheduleUpdatedData is MealScheduleUpdatedData


def test_is_a_meal_event():
    assert issubclass(MealScheduleUpdatedEvent, MealEvent)
    assert issubclass(MealScheduleUpdatedEvent, UserEvent)
    assert issubclass(MealScheduleUpdatedEvent, Event)


def test_declares_its_data_model():
    assert MealScheduleUpdatedEvent.data_model is MealScheduleUpdatedData
    assert issubclass(MealScheduleUpdatedData, BaseModel)


def test_the_factory_builds_it():
    built = MealScheduleUpdatedEventFactory()

    assert type(built) is MealScheduleUpdatedEvent
    assert built.event_type == 'meal_schedule_updated'
    assert built.action is EventAction.UPDATED


def test_it_round_trips_through_its_data():
    built = MealScheduleUpdatedEventFactory()
    parsed = built.parsed_data(MealScheduleUpdatedData)

    assert MealScheduleUpdatedData.model_validate(parsed.model_dump(mode='json')) == parsed
    assert parsed.model_dump(mode='json', exclude_unset=True) == built.data


@pytest.mark.parametrize('field', ['schedule_id', 'plan_id'])
def test_ids_in_data_are_strings(field):
    value = MealScheduleUpdatedEventFactory().data[field]

    assert isinstance(value, str)
    assert UUID(value)


def test_data_holds_no_names_or_emails():
    assert not any('email' in field or field.endswith('name') for field in MealScheduleUpdatedData.model_fields)


def test_data_refuses_extra_fields():
    assert MealScheduleUpdatedData.model_config.get('extra') == 'forbid'

    with pytest.raises(ValidationError) as error:
        MealScheduleUpdatedData.model_validate({**MealScheduleUpdatedEventFactory().data, 'not_a_field': 1})

    assert {item['type'] for item in error.value.errors()} == {'extra_forbidden'}


def test_an_extra_field_fails_at_creation():
    with pytest.raises(ValidationError):
        MealScheduleUpdatedEventFactory(data={**MealScheduleUpdatedEventFactory().data, 'not_a_field': 1})


@pytest.mark.parametrize('missing', ['schedule_id', 'plan_id', 'updated_fields'])
def test_a_missing_data_field_fails_at_creation(missing):
    values = dict(MealScheduleUpdatedEventFactory().data)
    del values[missing]

    with pytest.raises(ValidationError, match=missing):
        MealScheduleUpdatedEventFactory(data=values)


def test_empty_data_is_refused():
    with pytest.raises(ValidationError):
        MealScheduleUpdatedEventFactory(data={})
