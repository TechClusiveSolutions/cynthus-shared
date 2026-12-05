"""Public Meal Plan Access Requested signal class for the Cynthus project"""

from .action_type import SignalActionType
from .public_meal_plan_base import PublicMealPlanSignalBase


class PublicMealPlanAccessRequestedSignal(PublicMealPlanSignalBase):
    """Concrete signal: public.meal.plan.access_requested"""

    action = SignalActionType.ACCESS_REQUESTED
