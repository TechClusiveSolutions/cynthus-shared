"""MealSlot unit tests for the Cynthus project"""

from datetime import time, timezone

import pytest
from pydantic import ValidationError

from cynthus.core.resource import InvalidMealFrequency, MealSlot


def test_time_of_day_is_optional():
    slot = MealSlot(label='Dinner', position=1)

    assert slot.time_of_day is None


@pytest.mark.parametrize('text, expected', [('07:30', time(7, 30)), ('00:00', time(0, 0)), ('23:59', time(23, 59))])
def test_time_of_day_is_read_from_hh_mm_text(text, expected):
    assert MealSlot(label='Breakfast', position=1, time_of_day=text).time_of_day == expected


@pytest.mark.parametrize('label', ['x', 'x' * 50])
def test_label_length_bounds_are_accepted(label):
    assert MealSlot(label=label, position=1).label == label


@pytest.mark.parametrize('label', ['', '   ', 'x' * 51, None])
def test_bad_labels_are_refused(label):
    with pytest.raises(ValidationError):
        MealSlot(label=label, position=1)


@pytest.mark.parametrize('position', [0, -1, None, 'first', True])
def test_bad_positions_are_refused(position):
    with pytest.raises(ValidationError):
        MealSlot(label='Lunch', position=position)


@pytest.mark.parametrize('text', ['24:00', '7pm', '12:60', 'noon', '', '12:30:15', '12:30\n', '7:30'])
def test_bad_times_are_refused(text):
    with pytest.raises(ValidationError) as raised:
        MealSlot(label='Lunch', position=1, time_of_day=text)

    _assert_rule(raised, InvalidMealFrequency)


def test_is_frozen():
    with pytest.raises(ValidationError):
        MealSlot(label='Lunch', position=1).position = 2


def _assert_rule(raised, error_class):
    """The first error is a value error raised by the named rule"""

    error = raised.value.errors()[0]

    assert error['type'] == 'value_error'
    assert isinstance(error['ctx']['error'], error_class)


def test_a_time_object_is_accepted():
    assert MealSlot(label="Lunch", position=1, time_of_day=time(12, 30)).time_of_day == time(12, 30)


def test_a_time_object_with_a_time_zone_is_refused():
    with pytest.raises(ValidationError) as raised:
        MealSlot(label="Lunch", position=1, time_of_day=time(12, 30, tzinfo=timezone.utc))

    _assert_rule(raised, InvalidMealFrequency)


@pytest.mark.parametrize("value", [time(12, 30, 15), time(12, 30, 0, 5)])
def test_a_time_object_with_seconds_is_refused(value):
    with pytest.raises(ValidationError) as raised:
        MealSlot(label="Lunch", position=1, time_of_day=value)

    _assert_rule(raised, InvalidMealFrequency)
