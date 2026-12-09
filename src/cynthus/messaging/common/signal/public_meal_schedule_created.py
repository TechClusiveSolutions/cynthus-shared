"""Public Meal Schedule Created signal class for the Cynthus project"""

from .action_type import SignalActionType
from .public_meal_schedule_base import PublicMealScheduleSignalBase


class PublicMealScheduleCreatedSignal(PublicMealScheduleSignalBase):
    """Concrete signal: public.meal.schedule.created"""

    action = SignalActionType.CREATED
