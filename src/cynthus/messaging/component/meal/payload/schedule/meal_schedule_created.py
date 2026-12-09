"""Meal Schedule Created signal payload class for the Cynthus project"""

from typing import List, Optional

from pydantic import Field

from .....common import SignalPayload


class MealScheduleCreatedPayload(SignalPayload):
    """Represents the payload part of a public.meal.schedule.created signal message; ids and the configuration kind only"""

    schedule_id: str = Field(..., description='The identifier of the created schedule')
    plan_id: str = Field(..., description='The plan the schedule belongs to')
    workspace_id: str = Field(..., description='The workspace of the plan')
    configuration_kind: str = Field(..., description='The meal frequency kind of the schedule, for example three_a_day or custom')
    attendee_ids: List[str] = Field(default_factory=list, description='The users the schedule is for; empty when it is for everyone')
    place_id: Optional[str] = Field(default=None, description='The place the meals happen at, when there is one')
    position: int = Field(..., ge=1, description='The place of the schedule among the schedules of the plan, from 1')
