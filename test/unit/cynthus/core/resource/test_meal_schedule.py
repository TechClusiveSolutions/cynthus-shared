"""MealSchedule unit tests for the Cynthus project (AC8, AC9)"""

from datetime import date, time
from uuid import uuid4

import pytest
from pydantic import ValidationError

from cynthus.core.resource import (
    InvalidScheduleDays,
    MealFrequency,
    MealPlan,
    MealPlanFeature,
    MealSchedule,
    PlanCadence,
    ScheduleDays,
    WorkspaceResource,
)
from cynthus.core.system import Tenant, Workspace
from cynthus.core.test.factory import MealPlanFactory, MealScheduleFactory
from cynthus.core.user import User


@pytest.fixture(scope='module')
def workspace():
    user = User(first_name='John', last_name='Doe', email='John.Doe@example.com')
    tenant = Tenant(name='T00001', owner=user, type='personal')

    return Workspace(name='W00001', tenant=tenant, owner=user)


def _values(workspace, **changes):
    values = {
        'name': 'Lunches', 'workspace': workspace, 'plan_id': uuid4(),
        'configuration': MealFrequency(kind='one_a_day'), 'days': ScheduleDays(weekdays=[0]),
        'attendee_ids': (uuid4(),), 'place_id': None, 'position': 1,
    }
    values.update(changes)

    return values


def _schedule(workspace, **changes):
    return MealSchedule(**_values(workspace, **changes))


def _custom(*slots):
    return MealFrequency(kind='custom', slots=[
        {'label': label, 'position': n, 'starts_at': start, 'ends_at': end}
        for n, (label, start, end) in enumerate(slots, start=1)])


def test_is_a_workspace_resource(workspace):
    plan_id, place_id = uuid4(), uuid4()
    schedule = _schedule(workspace, plan_id=plan_id, place_id=place_id)

    assert isinstance(schedule, WorkspaceResource)
    assert (schedule.plan_id, schedule.place_id, schedule.position) == (plan_id, place_id, 1)


@pytest.mark.parametrize('name', ['x', 'x' * 100])
def test_name_bounds_are_accepted(workspace, name):
    assert _schedule(workspace, name=name).name == name


@pytest.mark.parametrize('changes', [
    {'name': ''}, {'name': 'x' * 101}, {'name': None},
    {'position': 0}, {'position': -1}, {'position': None},
    {'plan_id': None}, {'plan_id': 'nope'}, {'place_id': 'nope'},
    {'attendee_ids': ('nope',)}, {'attendee_ids': None},
    {'configuration': None}, {'days': None},
])
def test_bad_values_are_refused(workspace, changes):
    with pytest.raises(ValueError):
        _schedule(workspace, **changes)


@pytest.mark.parametrize('missing', ['plan_id', 'name', 'configuration', 'days', 'position'])
def test_required_fields(workspace, missing):
    values = _values(workspace)
    del values[missing]

    with pytest.raises(ValidationError):
        MealSchedule(**values)


def test_attendee_repeats_are_refused(workspace):
    person = uuid4()

    with pytest.raises(ValueError):
        _schedule(workspace, attendee_ids=(person, person))


@pytest.mark.parametrize('count', [0, 200])
def test_up_to_200_attendees(workspace, count):
    assert len(_schedule(workspace, attendee_ids=tuple(uuid4() for _ in range(count))).attendee_ids) == count


def test_over_200_attendees_are_refused(workspace):
    with pytest.raises(ValueError):
        _schedule(workspace, attendee_ids=tuple(uuid4() for _ in range(201)))


def test_required_features(workspace):
    assert _schedule(workspace).required_features == set()
    assert _schedule(workspace, configuration=_custom(('A', None, None))).required_features == {
        MealPlanFeature.CUSTOM_SCHEDULE}


@pytest.mark.parametrize('cadence, days, accepted', [
    ('daily', {}, True),
    ('daily', {'rule': 'r'}, False),
    ('weekly', {'weekdays': [0]}, True),
    ('weekly', {}, False),
    ('yearly', {'yearly_dates': [{'month': 1, 'day': 1}]}, True),
    ('yearly', {'weekdays': [0]}, False),
    ('custom', {'rule': 'r'}, True),
    ('custom', {}, False),
])
def test_validate_for(workspace, cadence, days, accepted):
    schedule = _schedule(workspace, days=ScheduleDays(**days))

    if accepted:
        schedule.validate_for(PlanCadence(cadence))
    else:
        with pytest.raises(InvalidScheduleDays):
            schedule.validate_for(PlanCadence(cadence))


@pytest.mark.parametrize('field, value', [
    ('position', 0), ('name', ''), ('attendee_ids', ('nope',)), ('attendee_ids', 'twice'), ('days', None),
])
def test_a_refused_assignment_changes_nothing(workspace, field, value):
    schedule = _schedule(workspace)
    before = schedule.model_dump()

    if value == 'twice':
        value = schedule.attendee_ids * 2

    with pytest.raises(ValueError):
        setattr(schedule, field, value)

    assert schedule.model_dump() == before


# The examples of acceptance criterion 9: standard kinds with times need no paid feature


def _timed(kind, label, start, end):
    return MealFrequency(kind=kind, slots=[{'label': label, 'position': 1, 'starts_at': start, 'ends_at': end}])


def _rebuilds(*built):
    for item in built:
        dumped = item.model_dump(mode='json')

        assert type(item).model_validate(dumped).model_dump(mode='json') == dumped


def _plan(cadence, end=date(2027, 12, 31)):
    plan = MealPlanFactory(cadence=cadence, start_date=date(2027, 1, 1), end_date=end)

    assert isinstance(plan, MealPlan)

    return plan


def _in(plan, **changes):
    schedule = MealScheduleFactory(workspace=plan.workspace, plan_id=plan.id_, **changes)
    schedule.validate_for(plan.cadence)

    return schedule


def test_jill_and_jack():
    plan = _plan(PlanCadence.WEEKLY)
    schedule = _in(plan, days=ScheduleDays(weekdays=range(5)), configuration=_timed('lunch_only', 'Lunch', '12:00', '13:00'),
                   attendee_ids=(uuid4(), uuid4()))

    assert plan.cycle_count == 53
    assert schedule.days.weekdays == (0, 1, 2, 3, 4)
    slot = schedule.configuration.slots[0]
    assert (slot.label, slot.starts_at, slot.ends_at) == ('Lunch', time(12), time(13))
    assert len(schedule.attendee_ids) == 2
    assert plan.required_features == schedule.required_features == set()
    _rebuilds(plan, schedule)


def test_fred_and_george():
    plan = _plan(PlanCadence.DAILY)
    schedule = _in(plan, days=ScheduleDays(), configuration=MealFrequency(kind='breakfast_and_dinner'),
                   attendee_ids=(uuid4(), uuid4()))

    assert plan.cycle_count == 365
    assert [slot.label for slot in schedule.configuration.slots] == ['Breakfast', 'Dinner']
    assert plan.required_features == set()
    assert schedule.required_features == set()
    _rebuilds(plan, schedule)


def test_nancy_and_drew():
    plan = _plan(PlanCadence.WEEKLY, end=date(2027, 3, 31))
    people, place = (uuid4(), uuid4()), uuid4()
    evenings = _in(plan, position=1, days=ScheduleDays(weekdays=[0, 4]), attendee_ids=people, place_id=place,
                   configuration=_timed('one_a_day', 'Dinner', '17:30', '18:00'))
    mornings = _in(plan, position=2, days=ScheduleDays(weekdays=[2]), attendee_ids=people, place_id=place,
                   configuration=_timed('breakfast_only', 'Breakfast', '07:00', '07:30'))

    assert evenings.plan_id == mornings.plan_id == plan.id_
    assert evenings.place_id == mornings.place_id == place
    assert plan.required_features == evenings.required_features == mornings.required_features == set()
    _rebuilds(plan, evenings, mornings)


def test_jill_with_jack_and_with_jane():
    plan = _plan(PlanCadence.WEEKLY)
    jill, jack, jane = uuid4(), uuid4(), uuid4()
    lunch = _in(plan, position=1, days=ScheduleDays(weekdays=[1]), attendee_ids=(jill, jack),
                configuration=MealFrequency(kind='lunch_only'))
    dinner = _in(plan, position=2, days=ScheduleDays(weekdays=[2]), attendee_ids=(jill, jane),
                 configuration=MealFrequency(kind='one_a_day'))

    assert lunch.plan_id == dinner.plan_id == plan.id_
    assert (lunch.attendee_ids, dinner.attendee_ids) == ((jill, jack), (jill, jane))
    assert plan.required_features == lunch.required_features == dinner.required_features == set()
    _rebuilds(plan, lunch, dinner)
