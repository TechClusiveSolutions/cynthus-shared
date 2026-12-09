"""Tests for cynthus.messaging.component.meal.message.meal_schedule_created (MealScheduleCreatedMessage)."""

import importlib
from datetime import datetime, timezone
from uuid import UUID, uuid4

import pytest
from pydantic import ValidationError

from cynthus.messaging.common.signal.lifecycle_action import LifecycleAction
from cynthus.messaging.common.signal.message import SignalMessage

MESSAGE_MODULE = 'cynthus.messaging.component.meal.message.meal_schedule_created'
PAYLOAD_MODULE = 'cynthus.messaging.component.meal.payload.schedule.meal_schedule_created'
SIGNAL_MODULE = 'cynthus.messaging.common.signal.public_meal_schedule_created'
ENVELOPE = ['lifecycle_action', 'correlation_id', 'organization_id', 'workspace_id', 'actor_id']
PAYLOAD = dict(schema_version=1, schedule_id='s-1', plan_id='p-1', workspace_id='w-1', configuration_kind='one_a_day', attendee_ids=['u-1'], place_id=None, position=1)


@pytest.fixture(scope='module')
def message_class(import_or_xfail):
    return getattr(import_or_xfail(MESSAGE_MODULE), 'MealScheduleCreatedMessage')


@pytest.fixture(scope='module')
def payload_class(import_or_xfail):
    return getattr(import_or_xfail(PAYLOAD_MODULE), 'MealScheduleCreatedPayload')


@pytest.fixture(scope='module')
def signal_class():
    return getattr(importlib.import_module(SIGNAL_MODULE), 'PublicMealScheduleCreatedSignal')


def envelope():
    return dict(lifecycle_action=LifecycleAction.CREATED, correlation_id=uuid4(), organization_id=uuid4(),
                workspace_id=uuid4(), actor_id=uuid4())


@pytest.fixture
def make(message_class, payload_class):
    def _make(**overrides):
        return message_class(**{**envelope(), 'payload': payload_class(**PAYLOAD), **overrides})

    return _make


def test_is_a_signal_message(message_class):
    assert issubclass(message_class, SignalMessage)


def test_event_type_defaults_to_the_signal_name(make, signal_class):
    assert make().event_type == signal_class.name == 'public.meal.schedule.created'


def test_payload_is_kept_as_the_declared_payload_type(make, payload_class):
    assert isinstance(make().payload, payload_class)


def test_envelope_values_are_preserved(make):
    values = envelope()

    message = make(**values)

    assert all(getattr(message, name) == value for name, value in values.items())


def test_payload_dictionaries_are_validated_into_the_payload_type(message_class, payload_class):
    message = message_class(**envelope(), payload=dict(PAYLOAD))

    assert message.payload == payload_class(**{**PAYLOAD, 'observed_at': message.payload.observed_at})


def test_payload_is_required(message_class):
    with pytest.raises(ValidationError):
        message_class(**envelope())


def test_invalid_payload_is_rejected(message_class):
    with pytest.raises(ValidationError):
        message_class(**envelope(), payload={'schema_version': 1})


def test_a_payload_of_the_wrong_type_is_refused(message_class):
    with pytest.raises(ValidationError):
        message_class(**envelope(), payload='not a payload')


@pytest.mark.parametrize('other', [('meal_schedule_updated', 'MealScheduleUpdatedPayload'), ('meal_schedule_deleted', 'MealScheduleDeletedPayload')])
def test_the_payload_of_another_schedule_signal_is_refused(message_class, import_or_xfail, other):
    wrong = getattr(import_or_xfail('cynthus.messaging.component.meal.payload.schedule.' + other[0]), other[1])
    values = {'schema_version': 1, 'schedule_id': 's', 'plan_id': 'p', 'workspace_id': 'w'}
    values.update({'configuration_kind': 'k', 'position': 1} if other[1].endswith('CreatedPayload') else
                  {'updated_fields': ['position']} if other[1].endswith('UpdatedPayload') else {})

    with pytest.raises(ValidationError):
        message_class(**envelope(), payload=wrong(**values))


@pytest.mark.parametrize('field', ENVELOPE)
def test_envelope_field_is_required(message_class, payload_class, field):
    values = {**envelope(), 'payload': payload_class(**PAYLOAD)}
    del values[field]

    with pytest.raises(ValidationError):
        message_class(**values)


def test_identifiers_must_be_uuids(make):
    with pytest.raises(ValidationError):
        make(correlation_id='not-a-uuid')


def test_event_id_is_generated_and_unique(make):
    first, second = make(), make()

    assert isinstance(first.event_id, UUID)
    assert first.event_id != second.event_id


def test_timestamp_defaults_to_the_current_utc_time(make):
    before = datetime.now(timezone.utc)
    message = make()

    assert message.timestamp.tzinfo is not None
    assert before <= message.timestamp <= datetime.now(timezone.utc)


def test_message_is_immutable(make):
    with pytest.raises(ValidationError):
        make().actor_id = uuid4()


def test_json_round_trip_preserves_the_message(make, message_class):
    message = make()

    assert message_class.model_validate_json(message.model_dump_json()) == message


def test_wire_format_carries_the_event_type_and_payload(make):
    wire = make().model_dump(mode='json')

    assert wire['event_type'] == 'public.meal.schedule.created'
    assert wire['payload']['schema_version'] == 1
    assert wire['payload']['schedule_id'] == 's-1'
