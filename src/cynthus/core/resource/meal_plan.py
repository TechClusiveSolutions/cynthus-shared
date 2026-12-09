"""Meal Plan resource model class for the Cynthus project"""

from __future__ import annotations

from datetime import date
from uuid import UUID

from pydantic import ConfigDict, Field, computed_field, model_validator

from .invalid_plan_cadence import InvalidPlanCadence
from .meal_plan_feature import MealPlanFeature
from .plan_access_rule import PlanAccessRule
from .plan_cadence import PlanCadence, _add_months
from .plan_role import PlanRole
from .plan_visibility import PlanVisibility
from .workspace_resource import WorkspaceResource

MAX_STANDARD_MONTHS = 60


class MealPlan(WorkspaceResource):
    """A meal plan of a workspace: how often and how long, who owns it and who can see it"""

    model_config = ConfigDict(validate_assignment=True)

    name: str = Field(min_length=1, max_length=100)
    owner_id: UUID
    created_by: UUID
    start_date: date
    end_date: date
    cadence: PlanCadence
    visibility: PlanVisibility = PlanVisibility.WORKSPACE

    @model_validator(mode='after')
    def _check_dates(self) -> MealPlan:
        if self.end_date < self.start_date:
            raise InvalidPlanCadence('the plan ends before it starts')

        return self

    def __setattr__(self, name: str, value: object) -> None:
        # pydantic keeps a refused value when a model validator fails on assignment; put the plan back as it was
        saved = dict(self.__dict__)

        try:
            super().__setattr__(name, value)
        except ValueError:
            self.__dict__.clear()
            self.__dict__.update(saved)
            raise

    @computed_field
    @property
    def cycle_count(self) -> int | None:
        """The number of cycles of the plan; None for a custom cadence"""

        return self.cadence.cycles(self.start_date, self.end_date)

    @property
    def required_features(self) -> set[MealPlanFeature]:
        """The advanced features the plan needs: a custom cadence, or a span of more than 5 years"""

        features = set()

        if self.cadence.required_feature is not None:
            features.add(self.cadence.required_feature)

        try:
            standard_end = _add_months(self.start_date, MAX_STANDARD_MONTHS)
        except OverflowError:
            # 5 years from the start is past the last supported date, so no end date can be longer
            standard_end = date.max

        if self.end_date > standard_end:
            features.add(MealPlanFeature.EXTENDED_SPAN)

        return features

    def access_rule(self, user_id: UUID, workspace_owner_id: UUID | None, role: PlanRole | None) -> PlanAccessRule:
        """The rule for ``user_id`` on this plan, given the workspace owner (from the token) and the user's role"""

        return PlanAccessRule(
            is_plan_owner=user_id == self.owner_id,
            is_workspace_owner=workspace_owner_id is not None and user_id == workspace_owner_id,
            role=role,
        )
