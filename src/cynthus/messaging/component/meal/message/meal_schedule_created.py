"""Meal Schedule Created signal message for the Cynthus project"""

from ....common import PublicMealScheduleCreatedSignal, SignalMessage
from ..payload import MealScheduleCreatedPayload


class MealScheduleCreatedMessage(SignalMessage[MealScheduleCreatedPayload]):
    """
        Represents a meal schedule created signal message

        Emitted by: `cynthus-meal` when a schedule is created in a plan.
        Functional Purpose: Notifies `cynthus-analysis`, `cynthus-scheduler` and `cynthus-audit` of the new schedule.
    """

    event_type: str = PublicMealScheduleCreatedSignal.name
