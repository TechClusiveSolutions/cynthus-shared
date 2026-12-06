"""Tests for cynthus.core.event.meal_event (MealEvent)"""

import cynthus.core.event as core_event
from cynthus.core.event import Event, MealEvent, UserEvent
from cynthus.core.event.meal_event import MealEvent as Direct


def test_is_exported_from_the_package():
    assert Direct is MealEvent
    assert core_event.MealEvent is MealEvent


def test_is_a_user_event():
    assert issubclass(MealEvent, UserEvent)
    assert issubclass(MealEvent, Event)
