"""MealPlanAccessRevoked signal message for the Cynthus project"""

from ....common import PublicMealPlanAccessRevokedSignal, SignalMessage
from ..payload import MealPlanAccessRevokedPayload


class MealPlanAccessRevokedMessage(SignalMessage[MealPlanAccessRevokedPayload]):
    """
        Represents a public.meal.plan.access_revoked signal message

        Emitted by: `cynthus-meal` when a member's role on a plan is revoked or the member leaves.
        Functional Purpose: Tells the member and the audit trail that access ended at once.
    """

    event_type: str = PublicMealPlanAccessRevokedSignal.name
