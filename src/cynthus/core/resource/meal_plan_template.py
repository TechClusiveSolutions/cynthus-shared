"""Meal Plan Template resource model class for the Cynthus project"""

from __future__ import annotations

from uuid import UUID

from pydantic import Field, model_validator

from .meal_schedule_template import MealScheduleTemplate
from .plan_cadence import PlanCadence
from .plan_visibility import PlanVisibility
from .workspace_resource import WorkspaceResource


class MealPlanTemplate(WorkspaceResource):
    """The reusable shape of a meal plan: cadence, span and schedules, with no dates, attendees or place"""

    name: str = Field(min_length=1, max_length=100)
    owner_id: UUID
    created_by: UUID
    cadence: PlanCadence
    span_days: int = Field(ge=1)
    visibility: PlanVisibility = PlanVisibility.WORKSPACE
    schedules: tuple[MealScheduleTemplate, ...] = Field(min_length=1)

    @model_validator(mode='after')
    def _check_days(self) -> MealPlanTemplate:
        for schedule in self.schedules:
            schedule.days.validate_for(self.cadence)

        return self
