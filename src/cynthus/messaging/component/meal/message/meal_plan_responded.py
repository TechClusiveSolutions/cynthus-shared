"""MealPlanResponded signal message for the Cynthus project"""

from ....common import PublicMealPlanRespondedSignal, SignalMessage
from ..payload import MealPlanRespondedPayload


class MealPlanRespondedMessage(SignalMessage[MealPlanRespondedPayload]):
    """
        Represents a public.meal.plan.responded signal message

        Emitted by: `cynthus-meal` when it has answered a `public.meal.plan.requested` signal.
        Functional Purpose: Returns the result, or a named error with a plain-sentence message, to `cynthus-core-api` under the same correlation id.
    """

    event_type: str = PublicMealPlanRespondedSignal.name
