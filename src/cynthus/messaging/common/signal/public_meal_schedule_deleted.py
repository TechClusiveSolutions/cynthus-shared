"""Public Meal Schedule Deleted signal class for the Cynthus project"""

from .action_type import SignalActionType
from .public_meal_schedule_base import PublicMealScheduleSignalBase


class PublicMealScheduleDeletedSignal(PublicMealScheduleSignalBase):
    """Concrete signal: public.meal.schedule.deleted"""

    action = SignalActionType.DELETED
