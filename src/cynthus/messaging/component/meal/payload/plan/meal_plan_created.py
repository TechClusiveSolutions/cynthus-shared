"""Meal Plan Created signal payload class for the Cynthus project"""

from datetime import date
from typing import Any, Dict, Optional

from pydantic import Field

from .....common import SignalPayload
from ..part.plan_role import PlanVisibilityName


class MealPlanCreatedPayload(SignalPayload):
    """Represents the payload part of a public.meal.plan.created signal message; schema 2 adds the owner, frequency, visibility and series"""

    plan_id: str = Field(..., description='The identifier of the created meal plan')
    horizon: str = Field(..., description='The planning horizon, e.g. week | month')
    start_date: date = Field(..., description='The first date covered by the plan')
    end_date: date = Field(..., description='The last date covered by the plan')
    meal_count: int = Field(..., description='The number of meals scheduled within the plan')
    astri_assisted: bool = Field(..., description='Whether Astri assisted in assembling the plan')

    workspace_id: Optional[str] = Field(default=None, description='The workspace of the plan (schema 2)')
    owner_id: Optional[str] = Field(default=None, description='The owner of the plan (schema 2)')
    created_by: Optional[str] = Field(default=None, description='Who created the plan (schema 2)')
    frequency: Optional[Dict[str, Any]] = Field(default=None, description='The meal frequency, for example {"kind": "three_a_day"} (schema 2)')
    visibility: Optional[PlanVisibilityName] = Field(default=None, description='workspace or private (schema 2)')
    series_id: Optional[str] = Field(default=None, description='The recurrence series of the plan (schema 2)')
