"""Meal Schedule Deleted signal payload class for the Cynthus project"""

from pydantic import Field

from .....common import SignalPayload


class MealScheduleDeletedPayload(SignalPayload):
    """Represents the payload part of a public.meal.schedule.deleted signal message"""

    schedule_id: str = Field(..., description='The identifier of the removed schedule')
    plan_id: str = Field(..., description='The plan the schedule belonged to')
    workspace_id: str = Field(..., description='The workspace of the plan')
