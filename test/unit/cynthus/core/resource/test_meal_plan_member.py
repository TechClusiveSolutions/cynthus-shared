"""MealPlanMember unit tests for the Cynthus project"""

from datetime import UTC, datetime
from uuid import uuid4

import pytest
from pydantic import ValidationError

from cynthus.core.resource import MealPlanMember, MemberSource, MemberStatus, PlanRole


def _member(**changes):
    values = {
        'plan_id': uuid4(), 'user_id': uuid4(), 'role': PlanRole.PLAN_CONTRIBUTOR,
        'source': MemberSource.ACCESS_REQUEST, 'granted_by': uuid4(), 'created_at': datetime(2026, 12, 5, tzinfo=UTC),
    }
    values.update(changes)

    return MealPlanMember(**values)


def test_holds_the_plan_id_not_the_plan():
    plan_id = uuid4()
    member = _member(plan_id=plan_id)

    assert member.plan_id == plan_id
    assert 'plan' not in MealPlanMember.model_fields


def test_status_defaults_to_active():
    assert _member().status == MemberStatus.ACTIVE


def test_values_are_read_from_their_text():
    member = _member(role='plan_admin', source='creator', status='left')

    assert (member.role, member.source, member.status) == (PlanRole.PLAN_ADMIN, MemberSource.CREATOR, MemberStatus.LEFT)


@pytest.mark.parametrize('changes', [
    {'role': 'owner'}, {'source': 'invite'}, {'status': 'banned'}, {'plan_id': 'x'}, {'user_id': None},
])
def test_bad_values_are_refused(changes):
    with pytest.raises(ValidationError):
        _member(**changes)
