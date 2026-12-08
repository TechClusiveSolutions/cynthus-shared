"""Meal Schedule Configuration resource model class for the Cynthus project"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from .meal_frequency import predefined_slots
from .meal_frequency_kind import MealFrequencyKind
from .meal_plan_feature import MealPlanFeature
from .meal_slot import MealSlot


class MealScheduleConfiguration(BaseModel):
    """A named set of meals that a person can choose for a schedule"""

    model_config = ConfigDict(frozen=True)

    kind: MealFrequencyKind
    name: str
    slots: tuple[MealSlot, ...]

    @property
    def required_feature(self) -> MealPlanFeature | None:
        return MealPlanFeature.CUSTOM_SCHEDULE if self.kind is MealFrequencyKind.CUSTOM else None


STANDARD_CONFIGURATIONS: tuple[MealScheduleConfiguration, ...] = tuple(
    MealScheduleConfiguration(kind=kind, name=name, slots=predefined_slots(kind))
    for kind, name in (
        (MealFrequencyKind.BREAKFAST_ONLY, 'Breakfast only'),
        (MealFrequencyKind.LUNCH_ONLY, 'Lunch only'),
        (MealFrequencyKind.ONE_A_DAY, 'One meal a day'),
        (MealFrequencyKind.TWO_A_DAY, 'Two meals a day'),
        (MealFrequencyKind.BREAKFAST_AND_DINNER, 'Breakfast and dinner'),
        (MealFrequencyKind.THREE_A_DAY, 'Three meals a day'),
        (MealFrequencyKind.THREE_AND_SNACKS, 'Three meals and snacks'),
    )
)


def configuration_for(kind: MealFrequencyKind) -> MealScheduleConfiguration | None:
    """The standard configuration of a predefined kind; None for custom"""

    return next((item for item in STANDARD_CONFIGURATIONS if item.kind == kind), None)
