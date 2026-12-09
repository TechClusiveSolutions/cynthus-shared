"""MealPlan unit tests for the Cynthus project (AC2, AC3)"""

from datetime import date
from uuid import uuid4

import pytest
from pydantic import ValidationError

from cynthus.core.resource import (
    InvalidPlanCadence,
    MealPlan,
    MealPlanFeature,
    PlanAccessRule,
    PlanCadence,
    PlanRole,
    PlanVisibility,
    WorkspaceResource,
)
from cynthus.core.system import Tenant, Workspace
from cynthus.core.user import User

TUESDAY = date(2027, 4, 6)
SUNDAY = date(2027, 4, 11)
OWNER = uuid4()
STANDARD = [PlanCadence.DAILY, PlanCadence.WEEKLY, PlanCadence.YEARLY]


@pytest.fixture(scope='module')
def workspace():
    user = User(first_name='John', last_name='Doe', email='John.Doe@example.com')
    tenant = Tenant(name='T00001', owner=user, type='personal')

    return Workspace(name='W00001', tenant=tenant, owner=user)


def _values(workspace, **changes):
    values = {
        'name': 'Spring', 'workspace': workspace, 'owner_id': OWNER, 'created_by': OWNER,
        'start_date': TUESDAY, 'end_date': date(2027, 5, 31), 'cadence': PlanCadence.WEEKLY,
    }
    values.update(changes)

    return values


def _plan(workspace, **changes):
    return MealPlan(**_values(workspace, **changes))


def _assert_cadence_rule(raised):
    error = raised.value.errors()[0]

    assert error['type'] == 'value_error'
    assert isinstance(error['ctx']['error'], InvalidPlanCadence)


def test_is_a_workspace_resource(workspace):
    plan = _plan(workspace)

    assert isinstance(plan, WorkspaceResource)
    assert plan.workspace == workspace
    assert plan.deleted_at is None
    assert plan.visibility == PlanVisibility.WORKSPACE


@pytest.mark.parametrize('field', [
    'place_id', 'week_start', 'duration', 'frequency', 'recurrence', 'series_id', 'series_index'])
def test_removed_fields(field):
    assert field not in MealPlan.model_fields


@pytest.mark.parametrize('missing', ['name', 'owner_id', 'created_by', 'start_date', 'end_date', 'cadence'])
def test_required_fields(workspace, missing):
    values = _values(workspace)
    del values[missing]

    with pytest.raises(ValidationError):
        MealPlan(**values)


@pytest.mark.parametrize('name', ['x', 'x' * 100])
def test_name_length_bounds_are_accepted(workspace, name):
    assert _plan(workspace, name=name).name == name


@pytest.mark.parametrize('changes', [
    {'name': ''}, {'name': 'x' * 101}, {'name': None}, {'owner_id': 'nope'}, {'created_by': 'nope'},
    {'start_date': None}, {'end_date': None}, {'end_date': ''}, {'cadence': None}, {'cadence': ''},
    {'cadence': 'monthly'}, {'visibility': 'public'},
])
def test_bad_values_are_refused(workspace, changes):
    with pytest.raises(ValidationError):
        _plan(workspace, **changes)


def test_an_end_before_the_start_is_refused(workspace):
    with pytest.raises(ValidationError, match='the plan ends before it starts') as raised:
        _plan(workspace, end_date=date(2027, 4, 5))

    _assert_cadence_rule(raised)


@pytest.mark.parametrize('start', [TUESDAY, SUNDAY])
def test_a_weekly_plan_may_start_on_any_day(workspace, start):
    assert _plan(workspace, start_date=start).start_date == start


@pytest.mark.parametrize('cadence', list(PlanCadence))
def test_cycle_count_is_the_cadence_cycles(workspace, cadence):
    plan = _plan(workspace, cadence=cadence)

    assert plan.cycle_count == cadence.cycles(plan.start_date, plan.end_date)
    assert plan.model_dump()['cycle_count'] == plan.cycle_count


def test_cycle_count_follows_an_assignment(workspace):
    plan = _plan(workspace)
    assert plan.cycle_count == 8

    plan.end_date = TUESDAY

    assert plan.cycle_count == 1


@pytest.mark.parametrize('cadence', list(PlanCadence))
@pytest.mark.parametrize('mode', ['python', 'json'])
def test_a_dump_round_trips(workspace, cadence, mode):
    plan = _plan(workspace, cadence=cadence)
    dumped = plan.model_dump(mode=mode)

    assert MealPlan.model_validate(dumped).model_dump(mode=mode) == dumped


@pytest.mark.parametrize('cadence', STANDARD)
def test_a_one_day_plan_on_the_last_date_builds(workspace, cadence):
    plan = _plan(workspace, cadence=cadence, start_date=date.max, end_date=date.max)

    assert plan.cycle_count == 1
    assert plan.required_features == set()


@pytest.mark.parametrize('start, end, extended', [
    (date(2027, 1, 1), date(2031, 12, 31), False),
    (date(2027, 1, 1), date(2032, 1, 1), True),
    (date(2028, 2, 29), date(2033, 2, 28), False),
    (date(2028, 2, 29), date(2033, 3, 1), True),
    (date(9999, 1, 1), date.max, False),
    (date(9995, 1, 1), date.max, False),
    (date(9996, 6, 15), date.max, False),
    (date(9994, 1, 1), date.max, True),
])
def test_extended_span(workspace, start, end, extended):
    plan = _plan(workspace, start_date=start, end_date=end)

    assert plan.required_features == ({MealPlanFeature.EXTENDED_SPAN} if extended else set())


def test_a_custom_cadence_needs_its_feature(workspace):
    plan = _plan(workspace, cadence=PlanCadence.CUSTOM)

    assert plan.required_features == {MealPlanFeature.CUSTOM_CADENCE}
    assert plan.cycle_count is None


def test_a_long_custom_plan_needs_both_features(workspace):
    plan = _plan(workspace, cadence=PlanCadence.CUSTOM, end_date=date(2040, 1, 1))

    assert plan.required_features == {MealPlanFeature.CUSTOM_CADENCE, MealPlanFeature.EXTENDED_SPAN}


@pytest.mark.parametrize('field, value', [
    ('end_date', date(2027, 4, 5)),
    ('start_date', date(2027, 6, 1)),
    ('cadence', 'monthly'),
    ('name', ''),
])
def test_a_refused_assignment_leaves_the_plan_as_it_was(workspace, field, value):
    plan = _plan(workspace)
    before = plan.model_dump()

    with pytest.raises(ValidationError):
        setattr(plan, field, value)

    assert plan.model_dump() == before


def test_assigning_an_end_before_the_start_names_the_rule(workspace):
    plan = _plan(workspace)

    with pytest.raises(ValidationError) as raised:
        plan.end_date = date(2027, 4, 5)

    _assert_cadence_rule(raised)


def test_access_rule_for_the_plan_owner(workspace):
    rule = _plan(workspace).access_rule(OWNER, uuid4(), None)

    assert isinstance(rule, PlanAccessRule)
    assert (rule.is_plan_owner, rule.is_workspace_owner, rule.role) == (True, False, None)


def test_access_rule_for_the_workspace_owner(workspace):
    workspace_owner = uuid4()
    rule = _plan(workspace).access_rule(workspace_owner, workspace_owner, None)

    assert (rule.is_plan_owner, rule.is_workspace_owner) == (False, True)


def test_access_rule_for_a_role_holder(workspace):
    rule = _plan(workspace).access_rule(uuid4(), uuid4(), PlanRole.PLAN_VIEWER)

    assert (rule.is_plan_owner, rule.is_workspace_owner, rule.role) == (False, False, PlanRole.PLAN_VIEWER)
    assert rule.can_delete is False


def test_access_rule_when_the_workspace_owner_is_unknown(workspace):
    assert _plan(workspace).access_rule(uuid4(), None, None).is_owner is False
