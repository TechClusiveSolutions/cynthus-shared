"""Tests for cynthus.messaging.common.signal.public_meal_schedule_base."""

import pytest

from cynthus.messaging.common.signal.public_meal_base import PublicMealSignalBase
from cynthus.messaging.common.signal.public_meal_schedule_base import PublicMealScheduleSignalBase


def test_is_an_abstract_signal_base():
    assert issubclass(PublicMealScheduleSignalBase, PublicMealSignalBase)


def test_sets_the_aggregate_component():
    assert PublicMealScheduleSignalBase.aggregate == 'schedule'


def test_remains_abstract_without_an_action():
    assert not hasattr(PublicMealScheduleSignalBase, 'action')


def test_cannot_be_completed_without_an_action_by_accident():
    with pytest.raises(TypeError, match='action'):
        class Incomplete(PublicMealScheduleSignalBase):
            pass


def test_a_subclass_with_an_action_produces_a_full_name():
    from cynthus.messaging.common.signal.action_type import SignalActionType

    class Concrete(PublicMealScheduleSignalBase):
        action = SignalActionType.UPDATED

    assert Concrete.name == 'public.meal.schedule.updated'
