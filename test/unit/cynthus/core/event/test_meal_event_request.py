"""Tests for cynthus.core.event.meal_event_request (MealEventRequest)"""

import cynthus.core.event as core_event
from cynthus.core.event import EventRequest, MealEventRequest
from cynthus.core.event.meal_event_request import MealEventRequest as Direct


def test_is_exported_from_the_package():
    assert Direct is MealEventRequest
    assert core_event.MealEventRequest is MealEventRequest


def test_is_an_event_request():
    assert issubclass(MealEventRequest, EventRequest)
