"""Public Meal Plan Requested signal class for the Cynthus project"""

from .action_type import SignalActionType
from .public_meal_plan_base import PublicMealPlanSignalBase


class PublicMealPlanRequestedSignal(PublicMealPlanSignalBase):
    """Concrete signal: public.meal.plan.requested"""

    action = SignalActionType.REQUESTED
