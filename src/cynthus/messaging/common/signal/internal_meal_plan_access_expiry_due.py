"""Internal Meal Plan Access Expiry Due signal class for the Cynthus project"""

from .action_type import SignalActionType
from .internal_meal_plan_base import InternalMealPlanSignalBase


class InternalMealPlanAccessExpiryDueSignal(InternalMealPlanSignalBase):
    """Concrete signal: internal.meal.plan.access_expiry_due"""

    action = SignalActionType.ACCESS_EXPIRY_DUE
