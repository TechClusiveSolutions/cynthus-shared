"""Meal Plan Created signal payload class for the Cynthus project"""

from datetime import date
from typing import Any, Dict, Optional

from pydantic import Field, model_validator

from .....common import SignalPayload
from ..part.plan_cadence import PlanCadenceName
from ..part.plan_role import PlanVisibilityName
from ..part.plan_schema import check_plan_schema


class MealPlanCreatedPayload(SignalPayload):
    """Represents the payload part of a public.meal.plan.created signal message; schema 2 adds the owner, frequency, visibility and series; schema 3 replaces frequency, series and horizon with cadence and schedules"""

    plan_id: str = Field(..., description='The identifier of the created meal plan')
    horizon: Optional[str] = Field(default=None, description='The planning horizon, e.g. week | month; required below schema 3, refused from schema 3')
    start_date: date = Field(..., description='The first date covered by the plan')
    end_date: date = Field(..., description='The last date covered by the plan')
    meal_count: int = Field(..., description='The number of meals scheduled within the plan')
    astri_assisted: bool = Field(..., description='Whether Astri assisted in assembling the plan')

    workspace_id: Optional[str] = Field(default=None, description='The workspace of the plan (schema 2)')
    owner_id: Optional[str] = Field(default=None, description='The owner of the plan (schema 2)')
    created_by: Optional[str] = Field(default=None, description='Who created the plan (schema 2)')
    frequency: Optional[Dict[str, Any]] = Field(default=None, description='The meal frequency, for example {"kind": "three_a_day"} (schema 2)')
    visibility: Optional[PlanVisibilityName] = Field(default=None, description='workspace or private (schema 2)')
    series_id: Optional[str] = Field(default=None, description='The recurrence series of the plan (schema 2; refused from schema 3)')
    cadence: Optional[PlanCadenceName] = Field(default=None, description='daily, weekly, yearly or custom (schema 3; required from schema 3)')
    cycle_count: Optional[int] = Field(default=None, ge=1, description='The number of cycles of the plan; null for a custom cadence (schema 3)')
    schedule_count: Optional[int] = Field(default=None, ge=0, description='The number of schedules of the plan (schema 3; required from schema 3)')

    @model_validator(mode='after')
    def _check_schema(self) -> 'MealPlanCreatedPayload':
        if self.schema_version < 3 and self.horizon is None:
            raise ValueError('schema 1 and 2 need horizon')

        check_plan_schema(self, ('cadence', 'schedule_count'))

        return self
