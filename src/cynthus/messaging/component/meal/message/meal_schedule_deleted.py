"""Meal Schedule Deleted signal message for the Cynthus project"""

from ....common import PublicMealScheduleDeletedSignal, SignalMessage
from ..payload import MealScheduleDeletedPayload


class MealScheduleDeletedMessage(SignalMessage[MealScheduleDeletedPayload]):
    """
        Represents a meal schedule deleted signal message

        Emitted by: `cynthus-meal` when a schedule is removed from a plan.
        Functional Purpose: Notifies `cynthus-analysis`, `cynthus-scheduler` and `cynthus-audit` to drop the schedule from their state.
    """

    event_type: str = PublicMealScheduleDeletedSignal.name
