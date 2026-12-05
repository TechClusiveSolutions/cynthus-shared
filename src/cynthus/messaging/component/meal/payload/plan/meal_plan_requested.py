"""MealPlanRequestedPayload signal payload class for the Cynthus project"""

from typing import Any, Dict, Literal, Optional

from pydantic import Field

from .....common import SignalPayload


class MealPlanRequestedPayload(SignalPayload):
    """Represents the payload part of a public.meal.plan.requested signal message"""

    schema_version: int = Field(default=1, ge=1, description='Version of this payload contract')

    operation: Literal[
        'create', 'get', 'list', 'update', 'delete', 'template_create', 'template_get', 'template_list',
        'template_update', 'template_delete', 'template_from_plan', 'plan_from_template', 'access_request',
        'access_answer', 'access_change', 'access_revoke', 'access_leave', 'members_list',
    ] = Field(..., description='What to do with plans, templates or plan roles')
    plan_id: Optional[str] = Field(default=None, description='The plan, template or request the operation is about')
    filters: Dict[str, Any] = Field(default_factory=dict, description='Narrows a list')
    data: Dict[str, Any] = Field(default_factory=dict, description='The fields to create or change with')
