"""MealPlanAccessRequested signal message for the Cynthus project"""

from ....common import PublicMealPlanAccessRequestedSignal, SignalMessage
from ..payload import MealPlanAccessRequestedPayload


class MealPlanAccessRequestedMessage(SignalMessage[MealPlanAccessRequestedPayload]):
    """
        Represents a public.meal.plan.access_requested signal message

        Emitted by: `cynthus-meal` when a member asks for a role on a plan (ADR-015).
        Functional Purpose: Tells the people who may answer that a request is pending for 5 days.
    """

    event_type: str = PublicMealPlanAccessRequestedSignal.name
