"""MealPlanAccessChanged signal message for the Cynthus project"""

from ....common import PublicMealPlanAccessChangedSignal, SignalMessage
from ..payload import MealPlanAccessChangedPayload


class MealPlanAccessChangedMessage(SignalMessage[MealPlanAccessChangedPayload]):
    """
        Represents a public.meal.plan.access_changed signal message

        Emitted by: `cynthus-meal` when a member's role on a plan is changed.
        Functional Purpose: Tells the member and the audit trail the new role.
    """

    event_type: str = PublicMealPlanAccessChangedSignal.name
