"""Tests for cynthus.messaging.common.signal.public_meal_schedule_created."""

from cynthus.messaging.common.signal.action_type import SignalActionType
from cynthus.messaging.common.signal.base import SignalBase
from cynthus.messaging.common.signal.domain_type import SignalDomainType
from cynthus.messaging.common.signal.public_meal_schedule_base import PublicMealScheduleSignalBase
from cynthus.messaging.common.signal.public_meal_schedule_created import PublicMealScheduleCreatedSignal


def test_name_is_the_dotted_signal_name():
    assert PublicMealScheduleCreatedSignal.name == 'public.meal.schedule.created'


def test_components():
    assert PublicMealScheduleCreatedSignal.visibility == 'public'
    assert PublicMealScheduleCreatedSignal.domain is SignalDomainType.MEAL
    assert PublicMealScheduleCreatedSignal.aggregate == 'schedule'
    assert PublicMealScheduleCreatedSignal.action is SignalActionType.CREATED


def test_derives_from_its_aggregate_base():
    assert issubclass(PublicMealScheduleCreatedSignal, PublicMealScheduleSignalBase)
    assert issubclass(PublicMealScheduleCreatedSignal, SignalBase)


def test_name_is_read_only_at_class_level():
    try:
        PublicMealScheduleCreatedSignal.name = 'public.meal.other.thing'
    except AttributeError:
        pass
    else:
        raise AssertionError('the name must not be assignable')

    assert PublicMealScheduleCreatedSignal.name == 'public.meal.schedule.created'


def test_is_a_concrete_signal_that_can_be_instantiated():
    assert isinstance(PublicMealScheduleCreatedSignal(), SignalBase)
