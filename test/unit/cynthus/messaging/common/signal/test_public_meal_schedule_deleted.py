"""Tests for cynthus.messaging.common.signal.public_meal_schedule_deleted."""

from cynthus.messaging.common.signal.action_type import SignalActionType
from cynthus.messaging.common.signal.base import SignalBase
from cynthus.messaging.common.signal.domain_type import SignalDomainType
from cynthus.messaging.common.signal.public_meal_schedule_base import PublicMealScheduleSignalBase
from cynthus.messaging.common.signal.public_meal_schedule_deleted import PublicMealScheduleDeletedSignal


def test_name_is_the_dotted_signal_name():
    assert PublicMealScheduleDeletedSignal.name == 'public.meal.schedule.deleted'


def test_components():
    assert PublicMealScheduleDeletedSignal.visibility == 'public'
    assert PublicMealScheduleDeletedSignal.domain is SignalDomainType.MEAL
    assert PublicMealScheduleDeletedSignal.aggregate == 'schedule'
    assert PublicMealScheduleDeletedSignal.action is SignalActionType.DELETED


def test_derives_from_its_aggregate_base():
    assert issubclass(PublicMealScheduleDeletedSignal, PublicMealScheduleSignalBase)
    assert issubclass(PublicMealScheduleDeletedSignal, SignalBase)


def test_name_is_read_only_at_class_level():
    try:
        PublicMealScheduleDeletedSignal.name = 'public.meal.other.thing'
    except AttributeError:
        pass
    else:
        raise AssertionError('the name must not be assignable')

    assert PublicMealScheduleDeletedSignal.name == 'public.meal.schedule.deleted'


def test_is_a_concrete_signal_that_can_be_instantiated():
    assert isinstance(PublicMealScheduleDeletedSignal(), SignalBase)
