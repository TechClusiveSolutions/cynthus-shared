"""Tests for cynthus.messaging.component.meal.payload.schedule.meal_schedule_created (MealScheduleCreatedPayload)."""

from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from cynthus.messaging.common.signal.payload import SignalPayload

MODULE = 'cynthus.messaging.component.meal.payload.schedule.meal_schedule_created'
REQUIRED = ['schema_version', 'schedule_id', 'plan_id', 'workspace_id', 'configuration_kind', 'position']
WRONG_TYPES = [
    ('schedule_id', [1]), ('plan_id', {'a': 1}), ('workspace_id', [1]), ('configuration_kind', [1]),
    ('attendee_ids', 'u-1'), ('attendee_ids', [1, 2]), ('place_id', [1]), ('position', 'first'),
    ('schema_version', 'one'),
]


@pytest.fixture(scope='module')
def payload_class(import_or_xfail):
    return getattr(import_or_xfail(MODULE), 'MealScheduleCreatedPayload')


def valid():
    return dict(schema_version=1, schedule_id='s-1', plan_id='p-1', workspace_id='w-1',
                configuration_kind='three_a_day', attendee_ids=['u-1', 'u-2'], place_id='pl-1', position=1)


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


@pytest.mark.parametrize('position', [0, -1])
def test_position_must_be_one_or_more(payload_class, position):
    with pytest.raises(ValidationError):
        payload_class(**{**valid(), 'position': position})


def test_position_one_is_accepted(payload_class):
    assert payload_class(**valid()).position == 1


def test_attendee_ids_default_to_empty(payload_class):
    values = valid()
    del values['attendee_ids']

    assert payload_class(**values).attendee_ids == []


def test_attendee_ids_may_be_given_empty(payload_class):
    assert payload_class(**{**valid(), 'attendee_ids': []}).attendee_ids == []


def test_place_id_may_be_none(payload_class):
    assert payload_class(**{**valid(), 'place_id': None}).place_id is None


def test_place_id_may_be_left_out(payload_class):
    values = valid()
    del values['place_id']

    assert payload_class(**values).place_id is None


def test_empty_strings_are_kept_as_given(payload_class):
    assert payload_class(**{**valid(), 'configuration_kind': ''}).configuration_kind == ''


def test_unknown_fields_are_ignored(payload_class):
    payload = payload_class(**{**valid(), 'name': 'Lunch', 'future_field': 1})

    assert not hasattr(payload, 'name')
    assert not hasattr(payload, 'future_field')


def test_carries_ids_only(payload_class):
    personal = {'name', 'email', 'display_name', 'days', 'slots', 'first_name', 'last_name'}

    assert not personal & set(payload_class.model_fields)


def test_payload_is_immutable(payload_class):
    with pytest.raises(ValidationError):
        payload_class(**valid()).position = 2


def test_observed_at_defaults_to_the_current_utc_time(payload_class):
    before = datetime.now(timezone.utc)
    payload = payload_class(**valid())

    assert payload.observed_at.tzinfo is not None
    assert before <= payload.observed_at <= datetime.now(timezone.utc)


def test_json_round_trip_preserves_the_payload(payload_class):
    payload = payload_class(**valid())

    assert payload_class.model_validate_json(payload.model_dump_json()) == payload


def test_dump_then_validate_round_trips(payload_class):
    payload = payload_class(**valid())

    assert payload_class.model_validate(payload.model_dump()) == payload
