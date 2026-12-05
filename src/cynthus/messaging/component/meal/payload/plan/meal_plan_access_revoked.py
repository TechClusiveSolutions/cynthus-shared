"""MealPlanAccessRevokedPayload signal payload class for the Cynthus project"""

from typing import Literal

from pydantic import Field

from .....common import SignalPayload
from ..part.plan_role import PlanRoleName


class MealPlanAccessRevokedPayload(SignalPayload):
    """Represents the payload part of a public.meal.plan.access_revoked signal message"""

    schema_version: int = Field(default=1, ge=1, description='Version of this payload contract')

    plan_id: str = Field(..., description='The plan')
    workspace_id: str = Field(..., description='The workspace of the plan')
    user_id: str = Field(..., description='The member whose role ended')
    role: PlanRoleName = Field(..., description='The role that ended')
    reason: Literal['revoked', 'left'] = Field(..., description='Revoked by someone who may grant, or left by the member')
    revoked_by: str = Field(..., description='Who ended it; the member when they left')
