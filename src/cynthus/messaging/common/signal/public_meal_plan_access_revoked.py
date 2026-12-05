"""Public Meal Plan Access Revoked signal class for the Cynthus project"""

from .action_type import SignalActionType
from .public_meal_plan_base import PublicMealPlanSignalBase


class PublicMealPlanAccessRevokedSignal(PublicMealPlanSignalBase):
    """Concrete signal: public.meal.plan.access_revoked"""

    action = SignalActionType.ACCESS_REVOKED
