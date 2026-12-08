"""MealSlot unit tests for the Cynthus project"""

from datetime import time, timezone

import pytest
from pydantic import ValidationError

from cynthus.core.resource import InvalidMealFrequency, MealSlot


def test_times_are_optional():
    slot = MealSlot(label='Dinner', position=1)

    assert (slot.starts_at, slot.ends_at) == (None, None)


@pytest.mark.parametrize('text, expected', [('07:30', time(7, 30)), ('00:00', time(0, 0)), ('23:59', time(23, 59))])
def test_starts_at_is_read_from_hh_mm_text(text, expected):
    assert MealSlot(label='Breakfast', position=1, starts_at=text).starts_at == expected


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
        MealSlot(label='Lunch', position=1, starts_at=text)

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
    assert MealSlot(label="Lunch", position=1, starts_at=time(12, 30)).starts_at == time(12, 30)


def test_a_time_object_with_a_time_zone_is_refused():
    with pytest.raises(ValidationError) as raised:
        MealSlot(label="Lunch", position=1, starts_at=time(12, 30, tzinfo=timezone.utc))

    _assert_rule(raised, InvalidMealFrequency)


@pytest.mark.parametrize("value", [time(12, 30, 15), time(12, 30, 0, 5)])
def test_a_time_object_with_seconds_is_refused(value):
    with pytest.raises(ValidationError) as raised:
        MealSlot(label="Lunch", position=1, starts_at=value)

    _assert_rule(raised, InvalidMealFrequency)


def test_the_old_field_is_gone():
    assert 'time_of_day' not in MealSlot.model_fields


@pytest.mark.parametrize('start, end', [('12:00', '13:00'), ('00:00', '23:59'), (time(12), time(12, 1)), ('12:00', None)])
def test_a_window_or_a_start_alone_is_accepted(start, end):
    slot = MealSlot(label='Lunch', position=1, starts_at=start, ends_at=end)

    assert (slot.ends_at is None) is (end is None)


@pytest.mark.parametrize('start, end', [
    ('13:00', '12:00'), ('12:00', '12:00'), ('22:00', '02:00'), ('23:00', '00:00'), (None, '13:00'),
    ('12:00', time(13, tzinfo=timezone.utc)), ('12:00', time(13, 0, 15)), ('12:00', time(13, 0, 0, 5)),
    ('12:00', '13:00:00'), ('12:00', '24:00'), ('12:00', '1pm'), ('12:00', ''), ('12:00', 13), ('12:00', '13:00+01:00'),
])
def test_bad_ends_are_refused(start, end):
    with pytest.raises(ValidationError) as raised:
        MealSlot(label='Lunch', position=1, starts_at=start, ends_at=end)

    _assert_rule(raised, InvalidMealFrequency)


@pytest.mark.parametrize('end, written', [('13:05', '13:05'), (None, None)])
def test_a_dump_writes_hh_mm_for_both(end, written):
    slot = MealSlot(label='Lunch', position=1, starts_at=time(7, 5), ends_at=end)
    dumped = slot.model_dump(mode='json')

    assert (dumped['starts_at'], dumped['ends_at']) == ('07:05', written)
    assert MealSlot.model_validate(dumped) == slot
