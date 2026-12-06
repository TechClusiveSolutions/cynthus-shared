"""Meal Frequency resource model class for the Cynthus project"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, model_validator

from .invalid_meal_frequency import InvalidMealFrequency
from .meal_frequency_kind import MealFrequencyKind
from .meal_slot import MealSlot

MAX_CUSTOM_SLOTS = 48

PREDEFINED_SLOTS: dict[MealFrequencyKind, tuple[str, ...]] = {
    MealFrequencyKind.ONE_A_DAY: ('Dinner',),
    MealFrequencyKind.TWO_A_DAY: ('Lunch', 'Dinner'),
    MealFrequencyKind.THREE_A_DAY: ('Breakfast', 'Lunch', 'Dinner'),
    MealFrequencyKind.THREE_AND_SNACKS: ('Breakfast', 'Snack', 'Lunch', 'Snack', 'Dinner'),
}


def predefined_slots(kind: MealFrequencyKind) -> tuple[MealSlot, ...]:
    """The slots of a predefined kind, in order, with no times of day"""

    return tuple(
        MealSlot(label=label, position=index) for index, label in enumerate(PREDEFINED_SLOTS[kind], start=1)
    )


class MealFrequency(BaseModel):
    """
        The meals of a day in a meal plan

        A predefined kind fills its own slots; a custom kind needs 1 to 48 slots at positions 1 to n, kept in position order. The wire form is
        ``{"kind": ..., "slots": [...]}``, and ``{"kind": "three_a_day"}`` is enough for a predefined kind.
    """

    model_config = ConfigDict(frozen=True)

    kind: MealFrequencyKind
    slots: tuple[MealSlot, ...] = ()

    @model_validator(mode='after')
    def _check_slots(self) -> MealFrequency:
        if self.kind is not MealFrequencyKind.CUSTOM:
            expected = predefined_slots(self.kind)

            if 'slots' in self.model_fields_set and self.slots != expected:
                raise InvalidMealFrequency(f'{self.kind.value} has its own slots')

            # The model is frozen; fill the predefined slots once, while it is built
            self.__dict__['slots'] = expected

            return self

        if not 1 <= len(self.slots) <= MAX_CUSTOM_SLOTS:
            raise InvalidMealFrequency(f'a custom frequency has 1 to {MAX_CUSTOM_SLOTS} slots')

        if sorted(slot.position for slot in self.slots) != list(range(1, len(self.slots) + 1)):
            raise InvalidMealFrequency('slot positions run from 1 to the number of slots, with no gaps or repeats')

        self.__dict__['slots'] = tuple(sorted(self.slots, key=lambda slot: slot.position))

        return self
