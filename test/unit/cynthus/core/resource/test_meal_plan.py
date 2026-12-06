"""MealPlan unit tests for the Cynthus project"""

from datetime import date
from uuid import uuid4

import pytest
from pydantic import ValidationError

from cynthus.core.resource import (
    InvalidPlanDuration,
    InvalidRecurrence,
    MealFrequency,
    MealPlan,
    PlanAccessRule,
    PlanDuration,
    PlanRecurrence,
    PlanRole,
    PlanVisibility,
    RecurrenceKind,
    WeekStart,
    WorkspaceResource,
)
from cynthus.core.system import Tenant, Workspace
from cynthus.core.user import User

MONDAY = date(2026, 12, 7)
SUNDAY = date(2026, 12, 6)
OWNER = uuid4()


@pytest.fixture(scope='module')
def workspace():
    user = User(first_name='John', last_name='Doe', email='John.Doe@example.com')
    tenant = Tenant(name='T00001', owner=user, type='personal')

    return Workspace(name='W00001', tenant=tenant, owner=user)


def _plan(workspace, **changes):
    values = {
        'name': 'Week one', 'workspace': workspace, 'owner_id': OWNER, 'created_by': OWNER,
        'duration': PlanDuration(kind='week'), 'frequency': MealFrequency(kind='three_a_day'),
        'start_date': MONDAY, 'week_start': WeekStart.MONDAY,
    }
    values.update(changes)

    return MealPlan(**values)


def test_is_a_workspace_resource(workspace):
    plan = _plan(workspace)

    assert isinstance(plan, WorkspaceResource)
    assert plan.workspace == workspace
    assert plan.deleted_at is None


def test_defaults(workspace):
    plan = _plan(workspace)

    assert plan.visibility == PlanVisibility.WORKSPACE
    assert plan.recurrence.kind == RecurrenceKind.NONE
    assert (plan.series_id, plan.series_index, plan.place_id) == (None, None, None)


@pytest.mark.parametrize('duration, start, week_start, end', [
    ({'kind': 'week'}, MONDAY, 'monday', date(2026, 12, 13)),
    ({'kind': 'week'}, SUNDAY, 'sunday', date(2026, 12, 12)),
    ({'kind': 'month'}, date(2026, 2, 15), 'monday', date(2026, 3, 14)),
    ({'kind': 'month'}, date(2028, 1, 31), 'sunday', date(2028, 2, 29)),
    ({'kind': 'year'}, date(2028, 2, 29), 'monday', date(2029, 2, 28)),
    ({'kind': 'custom', 'days': 1}, date(2026, 12, 9), 'monday', date(2026, 12, 9)),
    ({'kind': 'custom', 'days': 14}, date(2026, 12, 9), 'sunday', date(2026, 12, 22)),
])
def test_end_date_is_derived(workspace, duration, start, week_start, end):
    plan = _plan(workspace, duration=PlanDuration(**duration), start_date=start, week_start=week_start)

    assert plan.end_date == end


def test_a_matching_end_date_is_accepted(workspace):
    assert _plan(workspace, end_date=date(2026, 12, 13)).end_date == date(2026, 12, 13)


@pytest.mark.parametrize('end', [date(2026, 12, 12), date(2026, 12, 14), MONDAY])
def test_a_wrong_end_date_is_refused(workspace, end):
    with pytest.raises(ValidationError) as raised:
        _plan(workspace, end_date=end)

    _assert_rule(raised, InvalidPlanDuration)


@pytest.mark.parametrize('start, week_start', [(MONDAY, WeekStart.MONDAY), (SUNDAY, WeekStart.SUNDAY)])
def test_a_week_plan_starting_on_its_week_start_is_accepted(workspace, start, week_start):
    plan = _plan(workspace, start_date=start, week_start=week_start)

    assert plan.start_date.weekday() == week_start.weekday
    assert plan.week_start == week_start


@pytest.mark.parametrize('start, week_start', [
    (SUNDAY, WeekStart.MONDAY),
    (MONDAY, WeekStart.SUNDAY),
    (date(2026, 12, 9), WeekStart.MONDAY),
    (date(2026, 12, 9), WeekStart.SUNDAY),
])
def test_a_week_plan_not_starting_on_its_week_start_is_refused(workspace, start, week_start):
    with pytest.raises(ValidationError) as raised:
        _plan(workspace, start_date=start, week_start=week_start)

    _assert_rule(raised, InvalidPlanDuration)


@pytest.mark.parametrize('duration', [{'kind': 'month'}, {'kind': 'year'}, {'kind': 'custom', 'days': 5}])
def test_other_durations_may_start_on_any_day(workspace, duration):
    assert _plan(workspace, duration=PlanDuration(**duration), start_date=date(2026, 12, 9)).start_date


def test_week_start_must_be_sunday_or_monday(workspace):
    with pytest.raises(ValidationError):
        _plan(workspace, week_start='tuesday')


@pytest.mark.parametrize('name', ['x', 'x' * 100])
def test_name_length_bounds_are_accepted(workspace, name):
    assert _plan(workspace, name=name).name == name


@pytest.mark.parametrize('name', ['', 'x' * 101, None])
def test_bad_names_are_refused(workspace, name):
    with pytest.raises(ValidationError):
        _plan(workspace, name=name)


def test_a_recurrence_until_before_the_start_is_refused(workspace):
    with pytest.raises(ValidationError) as raised:
        _plan(workspace, recurrence=PlanRecurrence(kind='repeat', until=date(2026, 12, 1)))

    _assert_rule(raised, InvalidRecurrence)


def test_a_valid_recurrence_is_kept(workspace):
    plan = _plan(workspace, recurrence=PlanRecurrence(kind='repeat', count=4))

    assert plan.recurrence.count == 4


def test_series_fields(workspace):
    series = uuid4()
    plan = _plan(workspace, series_id=series, series_index=0, place_id=series)

    assert (plan.series_id, plan.series_index, plan.place_id) == (series, 0, series)


def test_a_negative_series_index_is_refused(workspace):
    with pytest.raises(ValidationError):
        _plan(workspace, series_index=-1)


def test_private_visibility(workspace):
    assert _plan(workspace, visibility='private').visibility == PlanVisibility.PRIVATE


def test_the_frequency_wire_form_is_accepted(workspace):
    assert len(_plan(workspace, frequency={'kind': 'one_a_day'}).frequency.slots) == 1


@pytest.mark.parametrize('field', ['owner_id', 'created_by'])
def test_ids_must_be_uuids(workspace, field):
    with pytest.raises(ValidationError):
        _plan(workspace, **{field: 'not-a-uuid'})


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
    rule = _plan(workspace).access_rule(uuid4(), None, None)

    assert rule.is_owner is False


def _assert_rule(raised, error_class):
    """The first error is a value error raised by the named rule"""

    error = raised.value.errors()[0]

    assert error['type'] == 'value_error'
    assert isinstance(error['ctx']['error'], error_class)


def test_assigning_a_start_date_re_derives_the_end_date(workspace):
    plan = _plan(workspace)
    plan.start_date = date(2026, 12, 14)

    assert plan.end_date == date(2026, 12, 20)


def test_assigning_a_duration_re_derives_the_end_date(workspace):
    plan = _plan(workspace)
    plan.duration = PlanDuration(kind='month')

    assert plan.end_date == date(2027, 1, 6)


def test_assigning_a_start_off_the_week_start_day_is_refused(workspace):
    plan = _plan(workspace)

    before = plan.model_dump()

    with pytest.raises(ValidationError):
        plan.start_date = date(2026, 12, 9)

    assert plan.model_dump() == before


def test_assigning_a_recurrence_until_before_the_start_is_refused(workspace):
    plan = _plan(workspace)

    before = plan.model_dump()

    with pytest.raises(ValidationError):
        plan.recurrence = PlanRecurrence(kind='repeat', until=date(2026, 12, 1))

    assert plan.model_dump() == before


def test_assigning_a_start_whose_end_passes_the_last_supported_date_is_refused_and_keeps_the_plan(workspace):
    plan = _plan(workspace, duration=PlanDuration(kind='custom', days=10))
    before = plan.model_dump()

    with pytest.raises(ValidationError) as raised:
        plan.start_date = date(9999, 12, 25)

    assert isinstance(raised.value.errors()[0]['ctx']['error'], InvalidPlanDuration)
    assert plan.model_dump() == before
    assert plan.end_date == plan.duration.end_date(plan.start_date)


def test_assigning_a_duration_whose_end_passes_the_last_supported_date_is_refused_and_keeps_the_plan(workspace):
    plan = _plan(workspace, start_date=date(9999, 12, 20), duration=PlanDuration(kind='custom', days=5))
    before = plan.model_dump()

    with pytest.raises(ValidationError):
        plan.duration = PlanDuration(kind='custom', days=20)

    assert plan.model_dump() == before
