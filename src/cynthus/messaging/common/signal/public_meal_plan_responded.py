"""Public Meal Plan Responded signal class for the Cynthus project"""

from .action_type import SignalActionType
from .public_meal_plan_base import PublicMealPlanSignalBase


class PublicMealPlanRespondedSignal(PublicMealPlanSignalBase):
    """Concrete signal: public.meal.plan.responded"""

    action = SignalActionType.RESPONDED
