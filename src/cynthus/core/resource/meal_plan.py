"""Meal Plan resource model class for the Cynthus project"""

from __future__ import annotations

from datetime import date
from uuid import UUID

from pydantic import ConfigDict, Field, PrivateAttr, model_validator

from ..user import WeekStart
from .invalid_plan_duration import InvalidPlanDuration
from .meal_frequency import MealFrequency
from .plan_access_rule import PlanAccessRule
from .plan_duration import PlanDuration
from .plan_duration_kind import PlanDurationKind
from .plan_recurrence import PlanRecurrence
from .plan_role import PlanRole
from .plan_visibility import PlanVisibility
from .workspace_resource import WorkspaceResource


class MealPlan(WorkspaceResource):
    """A meal plan of a workspace: a period of days, the meals of each day, who owns it and who can see it"""

    model_config = ConfigDict(validate_assignment=True)

    name: str = Field(min_length=1, max_length=100)
    owner_id: UUID
    created_by: UUID
    duration: PlanDuration
    frequency: MealFrequency
    start_date: date
    end_date: date | None = Field(default=None, description='Derived from the duration when omitted')
    week_start: WeekStart = Field(default=WeekStart.MONDAY, description='The owner\'s week start when the plan was made')
    visibility: PlanVisibility = PlanVisibility.WORKSPACE
    recurrence: PlanRecurrence = Field(default_factory=PlanRecurrence)
    series_id: UUID | None = None
    series_index: int | None = Field(default=None, ge=0)
    place_id: UUID | None = None

    # The end date last derived, so a change of start or duration re-derives an end date that was derived, not given
    _derived_end: date | None = PrivateAttr(default=None)

    @model_validator(mode='after')
    def _check_dates(self) -> MealPlan:
        if self.duration.kind is PlanDurationKind.WEEK and self.start_date.weekday() != self.week_start.weekday:
            raise InvalidPlanDuration(f'a week plan starts on a {self.week_start.value}')

        derived = self.duration.end_date(self.start_date)
        previous = (self.__pydantic_private__ or {}).get('_derived_end')

        if self.end_date is not None and self.end_date not in (derived, previous):
            raise InvalidPlanDuration(f'the plan ends on {derived.isoformat()}')

        self.recurrence.validate_for(self.start_date)

        # Written to __dict__, not assigned, so validate_assignment does not run this validator again
        self.__dict__['end_date'] = derived
        self._derived_end = derived

        return self

    def __setattr__(self, name: str, value: object) -> None:
        # pydantic keeps a refused value when a model validator fails on assignment; put the plan back as it was
        saved, private = dict(self.__dict__), dict(self.__pydantic_private__ or {})

        try:
            super().__setattr__(name, value)
        except ValueError:
            self.__dict__.clear()
            self.__dict__.update(saved)
            self.__pydantic_private__ = private
            raise

    def access_rule(self, user_id: UUID, workspace_owner_id: UUID | None, role: PlanRole | None) -> PlanAccessRule:
        """The rule for ``user_id`` on this plan, given the workspace owner (from the token) and the user's role"""

        return PlanAccessRule(
            is_plan_owner=user_id == self.owner_id,
            is_workspace_owner=workspace_owner_id is not None and user_id == workspace_owner_id,
            role=role,
        )
