"""MealPlanAccessAnswered signal message for the Cynthus project"""

from ....common import PublicMealPlanAccessAnsweredSignal, SignalMessage
from ..payload import MealPlanAccessAnsweredPayload


class MealPlanAccessAnsweredMessage(SignalMessage[MealPlanAccessAnsweredPayload]):
    """
        Represents a public.meal.plan.access_answered signal message

        Emitted by: `cynthus-meal` when an access request is allowed, denied or expires.
        Functional Purpose: Tells the requestor the outcome; an allowed request has granted the role.
    """

    event_type: str = PublicMealPlanAccessAnsweredSignal.name
