"""Tests for the meal plan request, response, access and tick signals (cynthus-shared issue 162, ADR-015)."""

from datetime import date, datetime, timezone

import pytest
from pydantic import ValidationError

from cynthus.messaging.common import (
    InternalMealPlanAccessExpiryDueSignal,
    PublicMealPlanAccessAnsweredSignal,
    PublicMealPlanAccessChangedSignal,
    PublicMealPlanAccessRequestedSignal,
    PublicMealPlanAccessRevokedSignal,
    PublicMealPlanRequestedSignal,
    PublicMealPlanRespondedSignal,
)
from cynthus.messaging.common.signal.action_type import SignalActionType
from cynthus.messaging.component.meal import (
    MealPlanAccessAnsweredMessage,
    MealPlanAccessAnsweredPayload,
    MealPlanAccessChangedMessage,
    MealPlanAccessChangedPayload,
    MealPlanAccessExpiryDueMessage,
    MealPlanAccessRequestedMessage,
    MealPlanAccessRequestedPayload,
    MealPlanAccessRevokedMessage,
    MealPlanAccessRevokedPayload,
    MealPlanCreatedPayload,
    MealPlanDeletedPayload,
    MealPlanDuePayload,
    MealPlanRequestedMessage,
    MealPlanRequestedPayload,
    MealPlanRespondedMessage,
    MealPlanRespondedPayload,
    MealPlanUpdatedPayload,
)
from cynthus.messaging.test.fixture.signal_message import default_envelope

PLAN = '7c1f0e2a-3b4d-4e5f-8a9b-0c1d2e3f4a5b'
WS = '3e2d1c0b-9a8f-4e7d-8c6b-5a4f3e2d1c0b'
OWNER = 'a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d'
MEMBER = 'b2c3d4e5-f6a7-4b8c-9d0e-1f2a3b4c5d6e'
ROLES = ['plan_viewer', 'plan_contributor', 'plan_manager', 'plan_admin', 'plan_super_admin']

# The catalog samples (cynthus docs/signals/signal-catalog.md)
SAMPLES = {
    'requested': {
        'schema_version': 1, 'operation': 'create', 'plan_id': None,
        'data': {'name': 'School week', 'owner_id': None, 'cadence': 'weekly', 'cycle_count': 8,
                 'start_date': '2027-01-18', 'end_date': '2027-03-14', 'place_id': None},
    },
    'responded': {
        'schema_version': 1, 'operation': 'create', 'status': 201,
        'result': {'plan_id': PLAN, 'end_date': '2027-01-24', 'visibility': 'workspace', 'my_role': 'owner',
                   'can_request_access': False},
        'error': None,
    },
    'access_requested': {
        'schema_version': 1, 'request_id': '0f9e8d7c-6b5a-4f3e-9d2c-1b0a9f8e7d6c',
        'event_request_id': 'c3d4e5f6-a7b8-4c9d-8e0f-1a2b3c4d5e6f', 'plan_id': PLAN, 'workspace_id': WS,
        'requestor_id': MEMBER, 'requested_role': 'plan_contributor', 'expires_at': '2027-01-15T14:00:00Z',
    },
    'access_answered': {
        'schema_version': 1, 'request_id': '0f9e8d7c-6b5a-4f3e-9d2c-1b0a9f8e7d6c',
        'event_request_id': 'd4e5f6a7-b8c9-4d0e-8f1a-2b3c4d5e6f7a', 'plan_id': PLAN, 'workspace_id': WS,
        'requestor_id': MEMBER, 'status': 'allowed', 'role': 'plan_contributor', 'decided_by': OWNER,
    },
    'access_changed': {
        'schema_version': 1, 'plan_id': PLAN, 'workspace_id': WS, 'user_id': MEMBER,
        'previous_role': 'plan_contributor', 'role': 'plan_manager', 'changed_by': OWNER,
    },
    'access_revoked': {
        'schema_version': 1, 'plan_id': PLAN, 'workspace_id': WS, 'user_id': MEMBER, 'role': 'plan_manager',
        'reason': 'revoked', 'revoked_by': OWNER,
    },
    'access_expiry_due': {'schema_version': 1, 'due_on': '2027-01-15'},
}
CREATED_V2 = {
    'schema_version': 2, 'plan_id': PLAN, 'workspace_id': WS, 'owner_id': OWNER, 'created_by': OWNER,
    'horizon': 'week', 'start_date': '2027-01-18', 'end_date': '2027-01-24', 'meal_count': 21,
    'astri_assisted': False, 'frequency': {'kind': 'three_a_day'}, 'visibility': 'workspace',
    'series_id': '5d6e7f80-9a1b-4c2d-8e3f-4a5b6c7d8e9f',
}

# name, signal, payload, message
CASES = [
    ('public.meal.plan.requested', PublicMealPlanRequestedSignal, MealPlanRequestedPayload,
     MealPlanRequestedMessage, 'requested'),
    ('public.meal.plan.responded', PublicMealPlanRespondedSignal, MealPlanRespondedPayload,
     MealPlanRespondedMessage, 'responded'),
    ('public.meal.plan.access_requested', PublicMealPlanAccessRequestedSignal, MealPlanAccessRequestedPayload,
     MealPlanAccessRequestedMessage, 'access_requested'),
    ('public.meal.plan.access_answered', PublicMealPlanAccessAnsweredSignal, MealPlanAccessAnsweredPayload,
     MealPlanAccessAnsweredMessage, 'access_answered'),
    ('public.meal.plan.access_changed', PublicMealPlanAccessChangedSignal, MealPlanAccessChangedPayload,
     MealPlanAccessChangedMessage, 'access_changed'),
    ('public.meal.plan.access_revoked', PublicMealPlanAccessRevokedSignal, MealPlanAccessRevokedPayload,
     MealPlanAccessRevokedMessage, 'access_revoked'),
    ('internal.meal.plan.access_expiry_due', InternalMealPlanAccessExpiryDueSignal, MealPlanDuePayload,
     MealPlanAccessExpiryDueMessage, 'access_expiry_due'),
]


# AC1
@pytest.mark.parametrize('name, signal, payload, message, sample', CASES)
def test_signal_renders_its_catalog_name(name, signal, payload, message, sample):
    assert signal.name == name


# AC2
@pytest.mark.parametrize('member, value', [
    ('ACCESS_REQUESTED', 'access_requested'), ('ACCESS_ANSWERED', 'access_answered'),
    ('ACCESS_CHANGED', 'access_changed'), ('ACCESS_REVOKED', 'access_revoked'),
    ('ACCESS_EXPIRY_DUE', 'access_expiry_due'),
])
def test_new_action_values(member, value):
    assert SignalActionType[member].value == value


# AC3
@pytest.mark.parametrize('name, signal, payload, message, sample', CASES)
def test_payload_accepts_the_catalog_sample_and_message_wraps_it(name, signal, payload, message, sample):
    body = payload.model_validate(SAMPLES[sample])
    msg = message(**default_envelope(), payload=body)

    assert msg.event_type == name
    assert payload.model_validate_json(body.model_dump_json()) == body


def test_new_payloads_default_to_schema_version_one():
    assert MealPlanDuePayload(due_on=date(2027, 1, 15)).schema_version == 1


def test_request_defaults():
    body = MealPlanRequestedPayload(operation='list')

    assert (body.plan_id, body.filters, body.data) == (None, {}, {})


def test_expired_answer_has_no_decider():
    body = MealPlanAccessAnsweredPayload.model_validate(
        {**SAMPLES['access_answered'], 'status': 'expired', 'decided_by': None})

    assert body.decided_by is None


def test_access_requested_expiry_is_a_utc_datetime():
    body = MealPlanAccessRequestedPayload.model_validate(SAMPLES['access_requested'])

    assert body.expires_at == datetime(2027, 1, 15, 14, tzinfo=timezone.utc)


def test_due_on_is_a_date():
    assert MealPlanDuePayload.model_validate(SAMPLES['access_expiry_due']).due_on == date(2027, 1, 15)


@pytest.mark.parametrize('role', ROLES)
def test_every_plan_role_is_accepted(role):
    body = MealPlanAccessChangedPayload.model_validate({**SAMPLES['access_changed'], 'role': role})

    assert body.role == role


@pytest.mark.parametrize('reason', ['revoked', 'left'])
def test_both_revoke_reasons_are_accepted(reason):
    assert MealPlanAccessRevokedPayload.model_validate({**SAMPLES['access_revoked'], 'reason': reason}).reason == reason


# AC4
@pytest.mark.parametrize('payload, sample, field, bad', [
    (MealPlanAccessRequestedPayload, 'access_requested', 'requested_role', 'admin'),
    (MealPlanAccessRequestedPayload, 'access_requested', 'requested_role', 'owner'),
    (MealPlanAccessAnsweredPayload, 'access_answered', 'status', 'withdrawn'),
    (MealPlanAccessAnsweredPayload, 'access_answered', 'role', 'super_admin'),
    (MealPlanAccessChangedPayload, 'access_changed', 'previous_role', 'manager'),
    (MealPlanAccessRevokedPayload, 'access_revoked', 'reason', 'expired'),
    (MealPlanRequestedPayload, 'requested', 'operation', 'share'),
    (MealPlanDuePayload, 'access_expiry_due', 'due_on', 'tomorrow'),
])
def test_unknown_values_are_refused(payload, sample, field, bad):
    with pytest.raises(ValidationError):
        payload.model_validate({**SAMPLES[sample], field: bad})


def test_unknown_visibility_is_refused():
    with pytest.raises(ValidationError):
        MealPlanCreatedPayload.model_validate({**CREATED_V2, 'visibility': 'public'})


# AC5
def test_version_two_created_sample_parses_with_dates():
    body = MealPlanCreatedPayload.model_validate(CREATED_V2)

    assert (body.start_date, body.end_date) == (date(2027, 1, 18), date(2027, 1, 24))
    assert (body.owner_id, body.visibility, body.frequency) == (OWNER, 'workspace', {'kind': 'three_a_day'})


def test_version_one_created_message_still_parses():
    body = MealPlanCreatedPayload.model_validate({
        'schema_version': 1, 'plan_id': PLAN, 'horizon': 'week', 'start_date': '2027-01-18T00:00:00',
        'end_date': '2027-01-24T00:00:00', 'meal_count': 21, 'astri_assisted': True,
    })

    assert body.start_date == date(2027, 1, 18)
    assert (body.owner_id, body.workspace_id, body.created_by, body.frequency, body.visibility,
            body.series_id) == (None, None, None, None, None, None)


@pytest.mark.parametrize('payload, values', [
    (MealPlanUpdatedPayload, {'schema_version': 2, 'plan_id': PLAN, 'updated_fields': ['name'],
                              'owner_id': OWNER, 'visibility': 'private', 'series_id': None}),
    (MealPlanDeletedPayload, {'schema_version': 2, 'plan_id': PLAN, 'owner_id': OWNER, 'visibility': 'workspace'}),
])
def test_updated_and_deleted_carry_the_version_two_fields(payload, values):
    body = payload.model_validate(values)

    assert body.owner_id == OWNER


# AC6
@pytest.mark.parametrize('name, signal, payload, message, sample', CASES)
def test_payloads_hold_ids_only(name, signal, payload, message, sample):
    personal = {'name', 'email', 'display_name', 'first_name', 'last_name', 'requestor_name', 'requestor_email'}

    assert not personal & set(payload.model_fields)


@pytest.mark.parametrize("status, decided_by", [("allowed", None), ("denied", None), ("expired", OWNER)])
def test_decider_must_match_the_status(status, decided_by):
    with pytest.raises(ValidationError):
        MealPlanAccessAnsweredPayload.model_validate(
            {**SAMPLES["access_answered"], "status": status, "decided_by": decided_by})


def test_the_recurrence_due_signal_is_gone():
    import cynthus.messaging.common as common
    import cynthus.messaging.component.meal as meal

    assert not hasattr(common, 'InternalMealPlanRecurrenceDueSignal')
    assert not hasattr(meal, 'MealPlanRecurrenceDueMessage')


def test_the_access_expiry_due_signal_stays():
    assert InternalMealPlanAccessExpiryDueSignal.name == 'internal.meal.plan.access_expiry_due'
    assert MealPlanDuePayload.model_validate(SAMPLES['access_expiry_due']).due_on == date(2027, 1, 15)
