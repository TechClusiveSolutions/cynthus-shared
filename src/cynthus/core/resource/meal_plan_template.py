"""Meal Plan Template resource model class for the Cynthus project"""

from __future__ import annotations

from uuid import UUID

from pydantic import Field

from .meal_frequency import MealFrequency
from .plan_duration import PlanDuration
from .plan_visibility import PlanVisibility
from .workspace_resource import WorkspaceResource


class MealPlanTemplate(WorkspaceResource):
    """The reusable shape of a meal plan: duration and frequency, with no dates or recurrence"""

    name: str = Field(min_length=1, max_length=100)
    owner_id: UUID
    created_by: UUID
    duration: PlanDuration
    frequency: MealFrequency
    visibility: PlanVisibility = PlanVisibility.WORKSPACE
    place_id: UUID | None = None
