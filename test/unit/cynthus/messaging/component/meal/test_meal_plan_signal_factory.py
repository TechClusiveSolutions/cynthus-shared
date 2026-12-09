"""Tests for MealPlanSignalFactory (issue 162)."""

import pytest

from cynthus.messaging.test.factory.meal.message import MealPlanSignalFactory

KINDS = ['requested', 'responded', 'access_requested', 'access_answered', 'access_changed', 'access_revoked',
         'access_expiry_due']


@pytest.mark.parametrize('kind', KINDS)
def test_each_kind_builds_its_signal(kind):
    message = getattr(MealPlanSignalFactory, kind)()

    assert message.event_type.endswith('.meal.plan.' + kind)


def test_overrides_apply_to_the_payload():
    assert MealPlanSignalFactory.access_revoked(reason='left').payload.reason == 'left'


def test_recurrence_due_is_gone():
    assert not hasattr(MealPlanSignalFactory, 'recurrence_due')


def test_the_create_sample_has_no_duration_or_frequency():
    data = MealPlanSignalFactory.requested().payload.data

    assert 'duration' not in data
    assert 'frequency' not in data
    assert data['cadence'] in ('daily', 'weekly', 'yearly', 'custom')
    assert {'start_date', 'end_date'} <= set(data)


def test_the_requested_sample_is_a_plan_create():
    payload = MealPlanSignalFactory.requested().payload

    assert payload.operation == 'create'
    assert payload.schedule_id is None
