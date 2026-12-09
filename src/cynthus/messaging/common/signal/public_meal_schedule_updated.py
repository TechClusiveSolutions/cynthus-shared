"""Public Meal Schedule Updated signal class for the Cynthus project"""

from .action_type import SignalActionType
from .public_meal_schedule_base import PublicMealScheduleSignalBase


class PublicMealScheduleUpdatedSignal(PublicMealScheduleSignalBase):
    """Concrete signal: public.meal.schedule.updated"""

    action = SignalActionType.UPDATED
