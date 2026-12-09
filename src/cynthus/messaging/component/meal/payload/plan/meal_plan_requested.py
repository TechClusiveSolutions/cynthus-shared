"""MealPlanRequestedPayload signal payload class for the Cynthus project"""

from typing import Any, Dict, Literal, Optional

from pydantic import Field, model_validator

from .....common import SignalPayload

SCHEDULE_OPERATIONS = ('create_schedule', 'get_schedule', 'list_schedules', 'update_schedule', 'delete_schedule')
SCHEDULE_ID_OPERATIONS = ('get_schedule', 'update_schedule', 'delete_schedule')
SCHEDULE_DATA_OPERATIONS = ('create_schedule', 'update_schedule')


class MealPlanRequestedPayload(SignalPayload):
    """Represents the payload part of a public.meal.plan.requested signal message"""

    schema_version: int = Field(default=1, ge=1, description='Version of this payload contract')

    operation: Literal[
        'create', 'get', 'list', 'update', 'delete', 'template_create', 'template_get', 'template_list',
        'template_update', 'template_delete', 'template_from_plan', 'plan_from_template', 'access_request',
        'access_answer', 'access_change', 'access_revoke', 'access_leave', 'members_list',
        'create_schedule', 'get_schedule', 'list_schedules', 'update_schedule', 'delete_schedule',
    ] = Field(..., description='What to do with plans, templates, plan roles or schedules')
    plan_id: Optional[str] = Field(default=None, description='The plan, template or request the operation is about')
    schedule_id: Optional[str] = Field(default=None, description='The schedule a schedule operation is about (schema 2)')
    filters: Dict[str, Any] = Field(default_factory=dict, description='Narrows a list')
    data: Dict[str, Any] = Field(default_factory=dict, description='The fields to create or change with')

    @model_validator(mode='after')
    def _check_operation(self) -> 'MealPlanRequestedPayload':
        if self.schedule_id is not None and self.operation not in SCHEDULE_ID_OPERATIONS:
            raise ValueError(f'{self.operation} does not take a schedule_id')

        if self.operation not in SCHEDULE_OPERATIONS:
            return self

        if self.schema_version < 2:
            raise ValueError(f'{self.operation} needs schema_version 2 or more')

        if not self.plan_id:
            raise ValueError(f'{self.operation} needs a plan_id')

        if self.operation in SCHEDULE_ID_OPERATIONS and not self.schedule_id:
            raise ValueError(f'{self.operation} needs a schedule_id')

        if self.operation in SCHEDULE_DATA_OPERATIONS and not self.data:
            raise ValueError(f'{self.operation} needs data')

        return self
