"""PlanAccessRule unit tests for the Cynthus project (AC3, part 2)"""

from itertools import product

import pytest
from pydantic import ValidationError

from cynthus.core.resource import PlanAccessRule, PlanPermission, PlanRole

ROLES = list(PlanRole)
PERMISSIONS = list(PlanPermission)
OWNERS = [(True, False), (False, True), (True, True)]


def _rule(plan_owner=False, workspace_owner=False, role=None):
    return PlanAccessRule(is_plan_owner=plan_owner, is_workspace_owner=workspace_owner, role=role)


@pytest.mark.parametrize('plan_owner, workspace_owner', OWNERS)
@pytest.mark.parametrize('role', [None, *ROLES])
def test_owners_can_do_everything_but_transfer_depends_on_plan_ownership(plan_owner, workspace_owner, role):
    rule = _rule(plan_owner, workspace_owner, role)

    assert rule.is_owner is True
    assert all(rule.can(permission) for permission in PERMISSIONS)
    assert rule.can_read_private is True
    assert rule.can_delete is True
    assert rule.can_transfer is plan_owner
    assert all(rule.may_grant(target) for target in ROLES)


@pytest.mark.parametrize('role, permission', list(product(ROLES, PERMISSIONS)))
def test_a_role_holder_can_what_the_role_can(role, permission):
    assert _rule(role=role).can(permission) is role.can(permission)


@pytest.mark.parametrize('role, target', list(product(ROLES, ROLES)))
def test_a_role_holder_may_grant_what_the_role_may(role, target):
    assert _rule(role=role).may_grant(target) is role.may_grant(target)


@pytest.mark.parametrize('role', ROLES)
def test_a_role_holder_reads_private_but_cannot_delete_or_transfer(role):
    rule = _rule(role=role)

    assert rule.is_owner is False
    assert rule.can_read_private is True
    assert rule.can_delete is False
    assert rule.can_transfer is False


def test_no_owner_and_no_role_can_do_nothing():
    rule = _rule()

    assert rule.is_owner is False
    assert not any(rule.can(permission) for permission in PERMISSIONS)
    assert rule.can_read_private is False
    assert rule.can_delete is False
    assert rule.can_transfer is False
    assert not any(rule.may_grant(target) for target in ROLES)


def test_role_defaults_or_accepts_none():
    assert PlanAccessRule(is_plan_owner=False, is_workspace_owner=False, role=None).role is None


def test_role_is_read_from_its_value():
    assert _rule(role='plan_manager').role is PlanRole.PLAN_MANAGER


def test_a_bad_role_is_refused():
    with pytest.raises(ValidationError):
        _rule(role='owner')


def test_is_frozen():
    with pytest.raises(ValidationError):
        _rule().is_plan_owner = True
