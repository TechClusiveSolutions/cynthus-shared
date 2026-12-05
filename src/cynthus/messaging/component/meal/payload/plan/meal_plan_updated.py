"""Meal Plan Updated signal payload class for the Cynthus project"""

from typing import Any, Dict, List, Optional

from pydantic import Field

from .....common import SignalPayload
from ..part.plan_role import PlanVisibilityName


class MealPlanUpdatedPayload(SignalPayload):
    """Represents the payload part of a public.meal.plan.updated signal message; schema 2 adds the owner, frequency, visibility and series"""

    plan_id: str = Field(..., description='The identifier of the modified meal plan')
    updated_fields: List[str] = Field(..., description='The names of the plan attributes that were changed')

    workspace_id: Optional[str] = Field(default=None, description='The workspace of the plan (schema 2)')
    owner_id: Optional[str] = Field(default=None, description='The owner of the plan (schema 2)')
    created_by: Optional[str] = Field(default=None, description='Who created the plan (schema 2)')
    frequency: Optional[Dict[str, Any]] = Field(default=None, description='The meal frequency, for example {"kind": "three_a_day"} (schema 2)')
    visibility: Optional[PlanVisibilityName] = Field(default=None, description='workspace or private (schema 2)')
    series_id: Optional[str] = Field(default=None, description='The recurrence series of the plan (schema 2)')
