"""Tests for cynthus.messaging.component.meal.payload.schedule.meal_schedule_deleted (MealScheduleDeletedPayload)."""

import pytest
from pydantic import ValidationError

from cynthus.messaging.common.signal.payload import SignalPayload

MODULE = 'cynthus.messaging.component.meal.payload.schedule.meal_schedule_deleted'
REQUIRED = ['schema_version', 'schedule_id', 'plan_id', 'workspace_id']
WRONG_TYPES = [('schedule_id', [1]), ('plan_id', {'a': 1}), ('workspace_id', [1]), ('schema_version', 'one')]


@pytest.fixture(scope='module')
def payload_class(import_or_xfail):
    return getattr(import_or_xfail(MODULE), 'MealScheduleDeletedPayload')


def valid():
    return dict(schema_version=1, schedule_id='s-1', plan_id='p-1', workspace_id='w-1')


def test_is_a_signal_payload(payload_class):
    assert issubclass(payload_class, SignalPayload)


def test_accepts_valid_data(payload_class):
    values = valid()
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


def test_schema_version_has_no_default(payload_class):
    assert payload_class.model_fields['schema_version'].is_required()


def test_schema_version_must_be_at_least_one(payload_class):
    with pytest.raises(ValidationError):
        payload_class(**{**valid(), 'schema_version': 0})


def test_unknown_fields_are_ignored(payload_class):
    payload = payload_class(**{**valid(), 'name': 'Lunch', 'position': 4})

    assert not hasattr(payload, 'name')
    assert not hasattr(payload, 'position')


def test_payload_is_immutable(payload_class):
    with pytest.raises(ValidationError):
        payload_class(**valid()).plan_id = 'p-2'


def test_json_round_trip_preserves_the_payload(payload_class):
    payload = payload_class(**valid())

    assert payload_class.model_validate_json(payload.model_dump_json()) == payload


def test_dump_then_validate_round_trips(payload_class):
    payload = payload_class(**valid())

    assert payload_class.model_validate(payload.model_dump()) == payload
