"""Integration (cynthus-shared issue 201, AC10): a schema 3 plan created message and a schedule created message are
serialised to JSON and parsed back through their message classes, as the broker would carry them."""

import json
from datetime import date
from uuid import uuid4

import pytest

from cynthus.messaging.common.signal.lifecycle_action import LifecycleAction
from cynthus.messaging.component.meal import (
    MealPlanCreatedMessage,
    MealPlanCreatedPayload,
    MealPlanRequestedPayload,
    MealScheduleCreatedMessage,
    MealScheduleCreatedPayload,
    MealScheduleDeletedMessage,
    MealScheduleDeletedPayload,
    MealScheduleUpdatedMessage,
    MealScheduleUpdatedPayload,
)


def _envelope():
    return dict(lifecycle_action=LifecycleAction.CREATED, correlation_id=uuid4(), organization_id=uuid4(),
                workspace_id=uuid4(), actor_id=uuid4())


def _plan_created():
    return MealPlanCreatedMessage(**_envelope(), payload=MealPlanCreatedPayload(
        schema_version=3, plan_id='p-1', workspace_id='w-1', owner_id='u-1', created_by='u-1',
        start_date=date(2027, 1, 18), end_date=date(2027, 3, 14), meal_count=56, astri_assisted=False,
        cadence='weekly', cycle_count=8, schedule_count=2))


def _schedule_created():
    return MealScheduleCreatedMessage(**_envelope(), payload=MealScheduleCreatedPayload(
        schema_version=1, schedule_id='s-1', plan_id='p-1', workspace_id='w-1', configuration_kind='three_a_day',
        attendee_ids=['u-1', 'u-2'], place_id=None, position=1))


def test_a_schema_3_plan_created_message_survives_the_wire():
    original = _plan_created()
    parsed = MealPlanCreatedMessage.model_validate_json(original.model_dump_json())

    assert parsed == original
    assert parsed.event_type == 'public.meal.plan.created'
    assert (parsed.payload.cadence, parsed.payload.cycle_count, parsed.payload.schedule_count) == ('weekly', 8, 2)
    assert (parsed.payload.start_date, parsed.payload.end_date) == (date(2027, 1, 18), date(2027, 3, 14))
    assert parsed.payload.horizon is None


def test_a_schedule_created_message_survives_the_wire():
    message = _schedule_created()
    parsed = MealScheduleCreatedMessage.model_validate_json(message.model_dump_json())

    assert parsed == message
    assert parsed.event_type == 'public.meal.schedule.created'
    assert parsed.payload.attendee_ids == ['u-1', 'u-2']
    assert parsed.payload.place_id is None


def test_the_wire_form_is_plain_json_with_the_dates_as_text():
    wire = json.loads(_plan_created().model_dump_json())

    assert wire['payload']['start_date'] == '2027-01-18'
    assert wire['payload']['schema_version'] == 3
    assert wire['event_type'] == 'public.meal.plan.created'


def test_the_two_messages_do_not_parse_as_each_others_class():
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        MealScheduleCreatedMessage.model_validate_json(_plan_created().model_dump_json())

    with pytest.raises(ValidationError):
        MealPlanCreatedMessage.model_validate_json(_schedule_created().model_dump_json())


def test_a_schedule_message_with_extra_payload_fields_from_a_newer_producer_still_parses():
    wire = json.loads(_schedule_created().model_dump_json())
    wire['payload']['future_field'] = 'x'

    parsed = MealScheduleCreatedMessage.model_validate_json(json.dumps(wire))

    assert parsed.payload.schedule_id == 's-1'


def test_updated_and_deleted_schedule_messages_survive_the_wire():
    updated = MealScheduleUpdatedMessage(**_envelope(), payload=MealScheduleUpdatedPayload(
        schema_version=1, schedule_id='s-1', plan_id='p-1', workspace_id='w-1', updated_fields=['position'],
        position=2))
    deleted = MealScheduleDeletedMessage(**_envelope(), payload=MealScheduleDeletedPayload(
        schema_version=1, schedule_id='s-1', plan_id='p-1', workspace_id='w-1'))

    assert MealScheduleUpdatedMessage.model_validate_json(updated.model_dump_json()) == updated
    assert MealScheduleDeletedMessage.model_validate_json(deleted.model_dump_json()) == deleted


def test_a_schedule_request_survives_the_wire():
    request = MealPlanRequestedPayload(schema_version=2, operation='update_schedule', plan_id='p-1',
                                       schedule_id='s-1', data={'position': 2})

    assert MealPlanRequestedPayload.model_validate_json(request.model_dump_json()) == request
