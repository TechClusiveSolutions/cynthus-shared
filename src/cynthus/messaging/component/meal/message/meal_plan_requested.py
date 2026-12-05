"""MealPlanRequested signal message for the Cynthus project"""

from ....common import PublicMealPlanRequestedSignal, SignalMessage
from ..payload import MealPlanRequestedPayload


class MealPlanRequestedMessage(SignalMessage[MealPlanRequestedPayload]):
    """
        Represents a public.meal.plan.requested signal message

        Emitted by: `cynthus-core-api` when a caller asks the meal module to create, get, list, update or delete a plan or a template, or to request, answer, change, revoke or leave a plan role.
        Functional Purpose: Hands the request to the meal module so the caller gets an immediate acknowledgement; the caller token travels as a message property.
    """

    event_type: str = PublicMealPlanRequestedSignal.name
