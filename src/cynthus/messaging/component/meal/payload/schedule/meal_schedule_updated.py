"""Meal Schedule Updated signal payload class for the Cynthus project"""

from typing import List, Optional

from pydantic import Field

from .....common import SignalPayload


class MealScheduleUpdatedPayload(SignalPayload):
    """Represents the payload part of a public.meal.schedule.updated signal message; ids and the configuration kind only"""

    schedule_id: str = Field(..., description='The identifier of the modified schedule')
    plan_id: str = Field(..., description='The plan the schedule belongs to')
    workspace_id: str = Field(..., description='The workspace of the plan')
    updated_fields: List[str] = Field(..., min_length=1, description='The names of the schedule attributes that were changed')

    configuration_kind: Optional[str] = Field(default=None, description='The new meal frequency kind, when it changed')
    attendee_ids: Optional[List[str]] = Field(default=None, description='The new attendees, when they changed')
    place_id: Optional[str] = Field(default=None, description='The new place, when it changed')
    position: Optional[int] = Field(default=None, ge=1, description='The new position, when it changed')
