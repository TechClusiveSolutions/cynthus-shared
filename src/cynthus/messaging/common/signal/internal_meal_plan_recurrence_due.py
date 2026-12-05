"""Internal Meal Plan Recurrence Due signal class for the Cynthus project"""

from .action_type import SignalActionType
from .internal_meal_plan_base import InternalMealPlanSignalBase


class InternalMealPlanRecurrenceDueSignal(InternalMealPlanSignalBase):
    """Concrete signal: internal.meal.plan.recurrence_due"""

    action = SignalActionType.RECURRENCE_DUE
