"""Meal factory tests for the Cynthus project"""

from cynthus.core.resource import MealFrequency, MealFrequencyKind, MealSlot, PlanRole
from cynthus.core.test.factory import MealPlanCreatedEventFactory, MealPlanFactory, MealPlanMemberFactory


def test_the_creator_member_is_a_manager():
    assert MealPlanMemberFactory().role is PlanRole.PLAN_MANAGER


def test_the_created_event_snapshots_a_custom_frequency_in_full():
    frequency = MealFrequency(
        kind=MealFrequencyKind.CUSTOM,
        slots=(MealSlot(label='Brunch', position=1), MealSlot(label='Supper', position=2)),
    )
    event = MealPlanCreatedEventFactory(resource=MealPlanFactory(frequency=frequency))

    assert MealFrequency.model_validate(event.data['frequency']) == frequency
