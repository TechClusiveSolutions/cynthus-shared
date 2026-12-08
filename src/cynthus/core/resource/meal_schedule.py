"""Meal Schedule resource model class for the Cynthus project"""

from __future__ import annotations

from uuid import UUID

from pydantic import ConfigDict, Field, field_validator

from .meal_frequency import MealFrequency
from .meal_frequency_kind import MealFrequencyKind
from .meal_plan_feature import MealPlanFeature
from .plan_cadence import PlanCadence
from .schedule_days import ScheduleDays
from .workspace_resource import WorkspaceResource

MAX_ATTENDEES = 200


class MealSchedule(WorkspaceResource):
    """One schedule of a meal plan: who eats, which meals on which days, and where"""

    model_config = ConfigDict(validate_assignment=True)

    plan_id: UUID
    name: str = Field(min_length=1, max_length=100)
    configuration: MealFrequency
    days: ScheduleDays
    attendee_ids: tuple[UUID, ...] = Field(default=(), max_length=MAX_ATTENDEES, description='Workspace user ids')
    place_id: UUID | None = None
    position: int = Field(ge=1)

    @field_validator('attendee_ids')
    @classmethod
    def _check_attendees(cls, value: tuple[UUID, ...]) -> tuple[UUID, ...]:
        if len(set(value)) != len(value):
            raise ValueError('an attendee is listed once')

        return value

    @property
    def required_features(self) -> set[MealPlanFeature]:
        if self.configuration.kind is MealFrequencyKind.CUSTOM:
            return {MealPlanFeature.CUSTOM_SCHEDULE}

        return set()

    def validate_for(self, cadence: PlanCadence) -> MealSchedule:
        """Check the days of the schedule against the cadence of its plan"""

        self.days.validate_for(cadence)

        return self
