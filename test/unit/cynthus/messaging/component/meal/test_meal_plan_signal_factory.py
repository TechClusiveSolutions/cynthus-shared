"""Tests for MealPlanSignalFactory (issue 162)."""

import pytest

from cynthus.messaging.test.factory.meal.message import MealPlanSignalFactory

KINDS = ['requested', 'responded', 'access_requested', 'access_answered', 'access_changed', 'access_revoked',
         'access_expiry_due', 'recurrence_due']


@pytest.mark.parametrize('kind', KINDS)
def test_each_kind_builds_its_signal(kind):
    message = getattr(MealPlanSignalFactory, kind)()

    assert message.event_type.endswith('.meal.plan.' + kind)


def test_overrides_apply_to_the_payload():
    assert MealPlanSignalFactory.access_revoked(reason='left').payload.reason == 'left'
