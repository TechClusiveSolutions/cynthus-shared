"""Public Meal Plan Access Changed signal class for the Cynthus project"""

from .action_type import SignalActionType
from .public_meal_plan_base import PublicMealPlanSignalBase


class PublicMealPlanAccessChangedSignal(PublicMealPlanSignalBase):
    """Concrete signal: public.meal.plan.access_changed"""

    action = SignalActionType.ACCESS_CHANGED
