"""MealPlanRecurrenceDue signal message for the Cynthus project"""

from ....common import InternalMealPlanRecurrenceDueSignal, SignalMessage
from ..payload import MealPlanDuePayload


class MealPlanRecurrenceDueMessage(SignalMessage[MealPlanDuePayload]):
    """
        Represents an internal.meal.plan.recurrence_due signal message

        Emitted by: `cynthus-scheduler` once a day.
        Functional Purpose: Asks the meal module to create the next plan of each series 7 days before the current plan starts.
    """

    event_type: str = InternalMealPlanRecurrenceDueSignal.name
