"""Public Meal Plan Access Answered signal class for the Cynthus project"""

from .action_type import SignalActionType
from .public_meal_plan_base import PublicMealPlanSignalBase


class PublicMealPlanAccessAnsweredSignal(PublicMealPlanSignalBase):
    """Concrete signal: public.meal.plan.access_answered"""

    action = SignalActionType.ACCESS_ANSWERED
