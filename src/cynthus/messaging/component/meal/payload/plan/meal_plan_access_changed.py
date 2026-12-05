"""MealPlanAccessChangedPayload signal payload class for the Cynthus project"""

from pydantic import Field

from .....common import SignalPayload
from ..part.plan_role import PlanRoleName


class MealPlanAccessChangedPayload(SignalPayload):
    """Represents the payload part of a public.meal.plan.access_changed signal message"""

    schema_version: int = Field(default=1, ge=1, description='Version of this payload contract')

    plan_id: str = Field(..., description='The plan')
    workspace_id: str = Field(..., description='The workspace of the plan')
    user_id: str = Field(..., description='The member whose role changed')
    previous_role: PlanRoleName = Field(..., description='The role before the change')
    role: PlanRoleName = Field(..., description='The role after the change')
    changed_by: str = Field(..., description='Who changed it')
