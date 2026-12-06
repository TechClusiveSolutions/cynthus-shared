"""MealPlanAccessRequest unit tests for the Cynthus project"""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from pydantic import ValidationError

from cynthus.core.resource import AccessRequestStatus, MealPlanAccessRequest, PlanRole
from cynthus.core.resource import meal_plan_access_request as module

CREATED = datetime(2026, 12, 5, 9, 30, tzinfo=UTC)


def _request(**changes):
    plan_id = uuid4()
    values = {
        'plan_id': plan_id, 'requestor_id': uuid4(), 'requested_role': PlanRole.PLAN_VIEWER,
        'subject_id': plan_id, 'created_at': CREATED,
    }
    values.update(changes)

    return MealPlanAccessRequest(**values)


def test_the_lifetime_is_five_days():
    assert module.ACCESS_REQUEST_LIFETIME == timedelta(days=5)


def test_defaults():
    request = _request()

    assert request.status == AccessRequestStatus.PENDING
    assert request.decided_by is None
    assert request.subject_type == 'plan'


def test_a_new_request_expires_five_days_after_it_is_created():
    assert _request().expires_at == CREATED + timedelta(days=5)


def test_a_request_without_a_creation_time_expires_five_days_from_now():
    values = {'plan_id': uuid4(), 'requestor_id': uuid4(), 'requested_role': 'plan_viewer', 'subject_id': uuid4()}
    before = datetime.now(UTC)
    request = MealPlanAccessRequest(**values)
    after = datetime.now(UTC)

    assert before + timedelta(days=5) <= request.expires_at <= after + timedelta(days=5)


def test_an_explicit_expiry_is_kept():
    expires = CREATED + timedelta(days=1)

    assert _request(expires_at=expires).expires_at == expires


def test_a_decided_request():
    decider = uuid4()
    request = _request(status='allowed', decided_by=decider)

    assert (request.status, request.decided_by) == (AccessRequestStatus.ALLOWED, decider)


@pytest.mark.parametrize('changes', [{'requested_role': 'owner'}, {'status': 'open'}, {'requestor_id': 'x'}])
def test_bad_values_are_refused(changes):
    with pytest.raises(ValidationError):
        _request(**changes)


def test_subject_id_defaults_to_the_plan_id():
    plan_id = uuid4()
    request = MealPlanAccessRequest(plan_id=plan_id, requestor_id=uuid4(), requested_role="plan_viewer")

    assert request.subject_id == plan_id


def test_an_explicit_subject_id_is_kept():
    subject = uuid4()
    request = _request(subject_id=subject)

    assert request.subject_id == subject
    assert request.subject_id != request.plan_id


@pytest.mark.parametrize('changes', [{}, {'subject_id': None, 'expires_at': None}])
def test_expires_at_and_subject_id_are_always_set(changes):
    plan_id = uuid4()
    request = MealPlanAccessRequest(
        plan_id=plan_id, requestor_id=uuid4(), requested_role='plan_viewer', created_at=CREATED, **changes)

    assert request.subject_id == plan_id
    assert request.expires_at == CREATED + timedelta(days=5)


def test_a_request_read_from_attributes_keeps_its_values():
    from types import SimpleNamespace

    request = _request()
    source = SimpleNamespace(**request.model_dump())

    assert MealPlanAccessRequest.model_validate(source, from_attributes=True) == request


def test_a_created_at_text_sets_the_expiry():
    values = {"plan_id": uuid4(), "requestor_id": uuid4(), "requested_role": "plan_viewer"}
    request = MealPlanAccessRequest(**values, created_at="2026-12-05T09:30:00+00:00")

    assert request.expires_at == CREATED + timedelta(days=5)


@pytest.mark.parametrize('created_at', [[2026], 'not a date'])
def test_a_created_at_that_is_not_a_date_and_time_is_refused(created_at):
    with pytest.raises(ValidationError, match='created_at is not a date and time'):
        MealPlanAccessRequest(plan_id=uuid4(), requestor_id=uuid4(), requested_role='plan_viewer', created_at=created_at)
