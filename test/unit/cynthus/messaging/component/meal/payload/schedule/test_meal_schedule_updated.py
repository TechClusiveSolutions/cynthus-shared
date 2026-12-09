"""Tests for cynthus.messaging.component.meal.payload.schedule.meal_schedule_updated (MealScheduleUpdatedPayload)."""

import pytest
from pydantic import ValidationError

from cynthus.messaging.common.signal.payload import SignalPayload

MODULE = 'cynthus.messaging.component.meal.payload.schedule.meal_schedule_updated'
REQUIRED = ['schema_version', 'schedule_id', 'plan_id', 'workspace_id', 'updated_fields']
OPTIONAL = ['configuration_kind', 'attendee_ids', 'place_id', 'position']
WRONG_TYPES = [
    ('schedule_id', [1]), ('plan_id', {'a': 1}), ('workspace_id', [1]), ('updated_fields', 'position'),
    ('updated_fields', [1]), ('configuration_kind', [1]), ('attendee_ids', 'u-1'), ('attendee_ids', [1]),
    ('place_id', [1]), ('position', 'first'),
]


@pytest.fixture(scope='module')
def payload_class(import_or_xfail):
    return getattr(import_or_xfail(MODULE), 'MealScheduleUpdatedPayload')


def valid():
    return dict(schema_version=1, schedule_id='s-1', plan_id='p-1', workspace_id='w-1', updated_fields=['position'])


def test_is_a_signal_payload(payload_class):
    assert issubclass(payload_class, SignalPayload)


def test_accepts_the_required_fields_only(payload_class):
    payload = payload_class(**valid())

    assert payload.updated_fields == ['position']
    assert [getattr(payload, name) for name in OPTIONAL] == [None, None, None, None]


def test_accepts_every_optional_field(payload_class):
    values = {**valid(), 'updated_fields': OPTIONAL, 'configuration_kind': 'one_a_day', 'attendee_ids': ['u-1'],
              'place_id': 'pl-1', 'position': 2}
    payload = payload_class(**values)

    assert all(getattr(payload, name) == value for name, value in values.items())


@pytest.mark.parametrize('field', REQUIRED)
def test_rejects_a_missing_required_field(payload_class, field):
    values = valid()
    del values[field]

    with pytest.raises(ValidationError):
        payload_class(**values)


@pytest.mark.parametrize('field, bad_value', WRONG_TYPES)
def test_rejects_a_value_of_the_wrong_type(payload_class, field, bad_value):
    with pytest.raises(ValidationError):
        payload_class(**{**valid(), field: bad_value})


def test_updated_fields_must_not_be_empty(payload_class):
    with pytest.raises(ValidationError):
        payload_class(**{**valid(), 'updated_fields': []})


def test_schema_version_has_no_default(payload_class):
    assert payload_class.model_fields['schema_version'].is_required()


def test_schema_version_must_be_at_least_one(payload_class):
    with pytest.raises(ValidationError):
        payload_class(**{**valid(), 'schema_version': 0})


def test_position_zero_is_refused_when_given(payload_class):
    with pytest.raises(ValidationError):
        payload_class(**{**valid(), 'position': 0})


def test_attendee_ids_may_be_emptied(payload_class):
    assert payload_class(**{**valid(), 'attendee_ids': []}).attendee_ids == []


def test_unknown_fields_are_ignored(payload_class):
    payload = payload_class(**{**valid(), 'name': 'Lunch'})

    assert not hasattr(payload, 'name')


def test_payload_is_immutable(payload_class):
    with pytest.raises(ValidationError):
        payload_class(**valid()).position = 3


def test_json_round_trip_preserves_the_payload(payload_class):
    payload = payload_class(**{**valid(), 'position': 2, 'attendee_ids': ['u-1']})

    assert payload_class.model_validate_json(payload.model_dump_json()) == payload


def test_dump_then_validate_round_trips(payload_class):
    payload = payload_class(**valid())

    assert payload_class.model_validate(payload.model_dump()) == payload
