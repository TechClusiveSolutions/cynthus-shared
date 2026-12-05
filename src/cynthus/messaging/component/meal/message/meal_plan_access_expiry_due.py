"""MealPlanAccessExpiryDue signal message for the Cynthus project"""

from ....common import InternalMealPlanAccessExpiryDueSignal, SignalMessage
from ..payload import MealPlanDuePayload


class MealPlanAccessExpiryDueMessage(SignalMessage[MealPlanDuePayload]):
    """
        Represents an internal.meal.plan.access_expiry_due signal message

        Emitted by: `cynthus-scheduler` once a day.
        Functional Purpose: Asks the meal module to expire the pending access requests past their 5 days.
    """

    event_type: str = InternalMealPlanAccessExpiryDueSignal.name
