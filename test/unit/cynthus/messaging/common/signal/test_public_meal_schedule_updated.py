"""Tests for cynthus.messaging.common.signal.public_meal_schedule_updated."""

from cynthus.messaging.common.signal.action_type import SignalActionType
from cynthus.messaging.common.signal.base import SignalBase
from cynthus.messaging.common.signal.domain_type import SignalDomainType
from cynthus.messaging.common.signal.public_meal_schedule_base import PublicMealScheduleSignalBase
from cynthus.messaging.common.signal.public_meal_schedule_updated import PublicMealScheduleUpdatedSignal


def test_name_is_the_dotted_signal_name():
    assert PublicMealScheduleUpdatedSignal.name == 'public.meal.schedule.updated'


def test_components():
    assert PublicMealScheduleUpdatedSignal.visibility == 'public'
    assert PublicMealScheduleUpdatedSignal.domain is SignalDomainType.MEAL
    assert PublicMealScheduleUpdatedSignal.aggregate == 'schedule'
    assert PublicMealScheduleUpdatedSignal.action is SignalActionType.UPDATED


def test_derives_from_its_aggregate_base():
    assert issubclass(PublicMealScheduleUpdatedSignal, PublicMealScheduleSignalBase)
    assert issubclass(PublicMealScheduleUpdatedSignal, SignalBase)


def test_name_is_read_only_at_class_level():
    try:
        PublicMealScheduleUpdatedSignal.name = 'public.meal.other.thing'
    except AttributeError:
        pass
    else:
        raise AssertionError('the name must not be assignable')

    assert PublicMealScheduleUpdatedSignal.name == 'public.meal.schedule.updated'


def test_is_a_concrete_signal_that_can_be_instantiated():
    assert isinstance(PublicMealScheduleUpdatedSignal(), SignalBase)
