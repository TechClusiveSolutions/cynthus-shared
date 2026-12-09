"""Meal Schedule Updated signal message for the Cynthus project"""

from ....common import PublicMealScheduleUpdatedSignal, SignalMessage
from ..payload import MealScheduleUpdatedPayload


class MealScheduleUpdatedMessage(SignalMessage[MealScheduleUpdatedPayload]):
    """
        Represents a meal schedule updated signal message

        Emitted by: `cynthus-meal` when a schedule is changed.
        Functional Purpose: Notifies `cynthus-analysis`, `cynthus-scheduler` and `cynthus-audit` that a schedule changed; `updated_fields` says what.
    """

    event_type: str = PublicMealScheduleUpdatedSignal.name
