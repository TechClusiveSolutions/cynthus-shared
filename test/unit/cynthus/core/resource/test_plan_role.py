"""PlanRole unit tests for the Cynthus project (AC3, part 1)"""

from itertools import product
from typing import get_args

import pytest

from cynthus.core.resource import PlanPermission, PlanRole

ORDER = ['plan_viewer', 'plan_contributor', 'plan_manager', 'plan_admin', 'plan_super_admin']

PERMISSIONS = {
    'plan_viewer': {'read'},
    'plan_contributor': {'read', 'write'},
    'plan_manager': {'read', 'write', 'manage'},
    'plan_admin': {'read', 'write', 'manage', 'grant'},
    'plan_super_admin': {'read', 'write', 'manage', 'grant'},
}

CEILING = {
    'plan_viewer': None, 'plan_contributor': None, 'plan_manager': None,
    'plan_admin': 'plan_admin', 'plan_super_admin': 'plan_super_admin',
}


def test_values_are_ordered_from_least_to_most():
    assert [role.value for role in PlanRole] == ORDER


def test_rank_follows_the_order():
    ranks = [PlanRole(value).rank for value in ORDER]

    assert all(isinstance(rank, int) for rank in ranks)
    assert ranks == sorted(ranks)
    assert len(set(ranks)) == len(ranks)


def test_values_equal_the_messaging_plan_role_names():
    from cynthus.messaging.component.meal.payload.part.plan_role import PlanRoleName

    assert [role.value for role in PlanRole] == list(get_args(PlanRoleName))


@pytest.mark.parametrize('role', ORDER)
def test_permissions(role):
    permissions = PlanRole(role).permissions

    assert isinstance(permissions, frozenset)
    assert permissions == frozenset(PlanPermission(value) for value in PERMISSIONS[role])


@pytest.mark.parametrize('role, permission', list(product(ORDER, [p.value for p in PlanPermission])))
def test_can_each_permission(role, permission):
    assert PlanRole(role).can(PlanPermission(permission)) is (permission in PERMISSIONS[role])


@pytest.mark.parametrize('role', ORDER)
def test_grant_ceiling(role):
    expected = CEILING[role]

    assert PlanRole(role).grant_ceiling == (None if expected is None else PlanRole(expected))


@pytest.mark.parametrize('role, target', list(product(ORDER, ORDER)))
def test_may_grant_every_pair(role, target):
    ceiling = CEILING[role]
    expected = ceiling is not None and ORDER.index(target) <= ORDER.index(ceiling)

    assert PlanRole(role).may_grant(PlanRole(target)) is expected


@pytest.mark.parametrize('value', ['', 'owner', 'viewer', None])
def test_other_values_are_refused(value):
    with pytest.raises(ValueError):
        PlanRole(value)


@pytest.mark.parametrize("left, right", list(product(ORDER, ORDER)))
def test_roles_compare_by_rank(left, right):
    a, b = PlanRole(left), PlanRole(right)
    i, j = ORDER.index(left), ORDER.index(right)

    assert (a < b, a <= b, a > b, a >= b) == (i < j, i <= j, i > j, i >= j)


@pytest.mark.parametrize("other", ["plan_viewer", "plan_super_admin", 1, None])
def test_ordering_against_a_non_role_is_refused(other):
    role = PlanRole.PLAN_MANAGER

    for compare in (lambda: role < other, lambda: role <= other, lambda: role > other, lambda: role >= other):
        with pytest.raises(TypeError):
            compare()
