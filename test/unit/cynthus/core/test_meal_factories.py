"""Meal factory tests for the Cynthus project (AC12)"""

import pytest

from cynthus.core import event as events
from cynthus.core import resource as resources
from cynthus.core.event import MealPlanCreatedData, MealPlanDeletedData, MealPlanUpdatedData
from cynthus.core.resource import STANDARD_CONFIGURATIONS, MealFrequency, PlanCadence, PlanRole
from cynthus.core.test import factory as factories
from cynthus.core.test.factory import (
    MealPlanCreatedEventFactory,
    MealPlanFactory,
    MealPlanMemberFactory,
    MealPlanTemplateFactory,
    MealPlanUpdatedEventFactory,
    MealScheduleFactory,
)
from cynthus.core.test.fixture import (  # noqa: F401  (a fixture is used by naming it as an argument)
    meal_event,
    meal_event_request,
    meal_plan,
    meal_plan_access_request,
    meal_plan_access_request_created_event,
    meal_plan_access_request_deleted_event,
    meal_plan_access_request_updated_event,
    meal_plan_created_event,
    meal_plan_deleted_event,
    meal_plan_member,
    meal_plan_member_created_event,
    meal_plan_member_deleted_event,
    meal_plan_member_updated_event,
    meal_plan_template,
    meal_plan_updated_event,
    meal_schedule,
    meal_schedule_configuration,
    meal_schedule_created_event,
    meal_schedule_deleted_event,
    meal_schedule_template,
    meal_schedule_updated_event,
)

RESOURCES = ['MealPlan', 'MealPlanTemplate', 'MealSchedule', 'MealPlanMember', 'MealPlanAccessRequest']
EVENTS = [
    f'{subject}{action}Event'
    for subject in ('MealPlan', 'MealSchedule', 'MealPlanMember', 'MealPlanAccessRequest')
    for action in ('Created', 'Updated', 'Deleted')
]


@pytest.mark.parametrize('name', RESOURCES)
def test_every_resource_factory_builds(name):
    assert type(getattr(factories, f'{name}Factory')()) is getattr(resources, name)


@pytest.mark.parametrize('name', EVENTS)
def test_every_event_factory_builds(name):
    assert type(getattr(factories, f'{name}Factory')()) is getattr(events, name)


def test_the_plan_factory_is_weekly():
    assert MealPlanFactory().cadence is PlanCadence.WEEKLY


def test_the_schedule_factory_fits_a_weekly_plan():
    MealScheduleFactory().validate_for(PlanCadence.WEEKLY)


def test_the_template_factory_fits_its_cadence():
    template = MealPlanTemplateFactory()

    for shape in template.schedules:
        shape.days.validate_for(template.cadence)


@pytest.mark.parametrize('configuration', STANDARD_CONFIGURATIONS, ids=lambda c: c.kind.value)
def test_a_schedule_builds_with_each_standard_configuration(configuration):
    schedule = MealScheduleFactory(configuration=MealFrequency(kind=configuration.kind))

    assert schedule.configuration.slots == configuration.slots
    assert schedule.required_features == set()


def test_the_creator_member_is_a_manager():
    assert MealPlanMemberFactory().role is PlanRole.PLAN_MANAGER


@pytest.mark.parametrize('cadence', list(PlanCadence))
def test_the_created_event_snapshots_the_cadence(cadence):
    plan = MealPlanFactory(cadence=cadence)
    data = MealPlanCreatedEventFactory(resource=plan).data

    assert (data['cadence'], data['cycle_count']) == (cadence.value, plan.cycle_count)
    assert not {'frequency', 'series_id'} & set(data)


def test_the_deleted_event_has_no_old_fields():
    assert not {'frequency', 'series_id'} & set(factories.MealPlanDeletedEventFactory().data)


def test_the_updated_event_has_no_old_fields():
    assert not {'frequency', 'series_id'} & set(MealPlanUpdatedEventFactory().data)


FIXTURES = [
    'meal_event',
    'meal_event_request',
    'meal_plan',
    'meal_plan_template',
    'meal_schedule',
    'meal_schedule_configuration',
    'meal_schedule_template',
    'meal_plan_member',
    'meal_plan_access_request',
    'meal_plan_created_event',
    'meal_plan_updated_event',
    'meal_plan_deleted_event',
    'meal_schedule_created_event',
    'meal_schedule_updated_event',
    'meal_schedule_deleted_event',
    'meal_plan_member_created_event',
    'meal_plan_member_updated_event',
    'meal_plan_member_deleted_event',
    'meal_plan_access_request_created_event',
    'meal_plan_access_request_updated_event',
    'meal_plan_access_request_deleted_event',
]


@pytest.mark.parametrize('name', FIXTURES)
def test_every_meal_fixture_builds_its_class(request, name):
    expected = ''.join(part.title() for part in name.split('_'))
    module = events if name.endswith(('event', 'request')) and name != 'meal_plan_access_request' else resources

    assert type(request.getfixturevalue(name)) is getattr(module, expected)


@pytest.mark.parametrize('data_model', [MealPlanCreatedData, MealPlanUpdatedData, MealPlanDeletedData])
def test_plan_data_refuses_an_unknown_cadence(data_model):
    with pytest.raises(ValueError, match='cadence'):
        data_model(plan_id='p', cadence='monthly')
