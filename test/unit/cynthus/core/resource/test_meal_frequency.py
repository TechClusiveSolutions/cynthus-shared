"""MealFrequency unit tests for the Cynthus project (AC2)"""

from datetime import time

import pytest
from pydantic import ValidationError

from cynthus.core.resource import InvalidMealFrequency, MealFrequency, MealFrequencyKind, MealSlot

PREDEFINED = {
    'breakfast_only': ['Breakfast'],
    'lunch_only': ['Lunch'],
    'one_a_day': ['Dinner'],
    'two_a_day': ['Lunch', 'Dinner'],
    'breakfast_and_dinner': ['Breakfast', 'Dinner'],
    'three_a_day': ['Breakfast', 'Lunch', 'Dinner'],
    'three_and_snacks': ['Breakfast', 'Snack', 'Lunch', 'Snack', 'Dinner'],
}


def _slots(count, **extra):
    return [{'label': f'Meal {n}', 'position': n, **extra} for n in range(1, count + 1)]


@pytest.mark.parametrize('kind, labels', PREDEFINED.items())
def test_predefined_kinds_fill_their_slots(kind, labels):
    frequency = MealFrequency(kind=kind)

    assert frequency.kind == MealFrequencyKind(kind)
    assert [slot.label for slot in frequency.slots] == labels
    assert [slot.position for slot in frequency.slots] == list(range(1, len(labels) + 1))
    assert all(slot.starts_at is None and slot.ends_at is None for slot in frequency.slots)
    assert all(isinstance(slot, MealSlot) for slot in frequency.slots)


def test_the_wire_form_with_only_a_kind_is_accepted():
    frequency = MealFrequency.model_validate({'kind': 'three_a_day'})

    assert len(frequency.slots) == 3


def test_the_wire_form_round_trips():
    dumped = MealFrequency(kind='two_a_day').model_dump(mode='json')

    assert set(dumped) == {'kind', 'slots'}
    assert dumped['kind'] == 'two_a_day'
    assert MealFrequency.model_validate(dumped) == MealFrequency(kind='two_a_day')


@pytest.mark.parametrize('count', [1, 48])
def test_custom_accepts_1_to_48_slots(count):
    frequency = MealFrequency(kind='custom', slots=_slots(count))

    assert len(frequency.slots) == count


def test_custom_slots_may_have_times():
    frequency = MealFrequency(kind='custom', slots=[
        {'label': 'Early', 'position': 1, 'starts_at': '06:15', 'ends_at': '07:00'},
        {'label': 'Late', 'position': 2},
    ])

    assert (frequency.slots[0].starts_at, frequency.slots[0].ends_at) == (time(6, 15), time(7, 0))
    assert frequency.slots[1].starts_at is None


def test_custom_slots_come_back_sorted_by_position():
    frequency = MealFrequency(kind='custom', slots=[
        {'label': 'C', 'position': 3}, {'label': 'A', 'position': 1}, {'label': 'B', 'position': 2}])

    assert [slot.position for slot in frequency.slots] == [1, 2, 3]
    assert [slot.label for slot in frequency.slots] == ['A', 'B', 'C']


@pytest.mark.parametrize('kind', [*PREDEFINED, 'custom'])
def test_slots_are_a_tuple_and_the_frequency_is_hashable(kind):
    slots = _slots(2) if kind == 'custom' else None
    frequency = MealFrequency(kind=kind, slots=slots) if slots else MealFrequency(kind=kind)

    assert isinstance(frequency.slots, tuple)
    assert hash(frequency) == hash(MealFrequency.model_validate(frequency.model_dump()))
    assert len({frequency, MealFrequency.model_validate(frequency.model_dump())}) == 1


@pytest.mark.parametrize('slots', [
    [],
    _slots(49),
    [{'label': 'A', 'position': 1}, {'label': 'B', 'position': 3}],
    [{'label': 'A', 'position': 2}],
    [{'label': 'A', 'position': 1}, {'label': 'B', 'position': 1}],
], ids=['empty', '49', 'gap', 'not-from-1', 'repeat'])
def test_bad_custom_slots_are_refused(slots):
    with pytest.raises(ValidationError) as raised:
        MealFrequency(kind='custom', slots=slots)

    _assert_rule(raised, InvalidMealFrequency)


def test_custom_with_none_slots_is_refused():
    with pytest.raises(ValidationError):
        MealFrequency(kind='custom', slots=None)


def test_custom_without_slots_is_refused():
    with pytest.raises(ValidationError) as raised:
        MealFrequency(kind='custom')

    _assert_rule(raised, InvalidMealFrequency)


def test_a_bad_time_is_refused():
    with pytest.raises(ValidationError) as raised:
        MealFrequency(kind='custom', slots=[{'label': 'A', 'position': 1, 'starts_at': '25:00'}])

    _assert_rule(raised, InvalidMealFrequency)


@pytest.mark.parametrize('kind', list(PREDEFINED))
def test_a_predefined_kind_given_other_slots_is_refused(kind):
    with pytest.raises(ValidationError) as raised:
        MealFrequency(kind=kind, slots=_slots(1))

    _assert_rule(raised, InvalidMealFrequency)


@pytest.mark.parametrize('kind', ['', 'four_a_day', None])
def test_unknown_kinds_are_refused(kind):
    with pytest.raises(ValidationError):
        MealFrequency(kind=kind)


def test_is_frozen():
    with pytest.raises(ValidationError):
        MealFrequency(kind='one_a_day').kind = MealFrequencyKind.TWO_A_DAY


def _assert_rule(raised, error_class):
    """The first error is a value error raised by the named rule"""

    error = raised.value.errors()[0]

    assert error['type'] == 'value_error'
    assert isinstance(error['ctx']['error'], error_class)


@pytest.mark.parametrize('slots', [[], ()])
def test_explicitly_empty_slots_on_a_predefined_kind_are_refused(slots):
    with pytest.raises(ValidationError) as raised:
        MealFrequency(kind='three_a_day', slots=slots)

    _assert_rule(raised, InvalidMealFrequency)


# D8: a predefined kind fixes labels and positions; its slots may carry times


def _timed(labels):
    return [{'label': label, 'position': n, 'starts_at': f'{n + 6:02d}:00', 'ends_at': f'{n + 6:02d}:30'}
            for n, label in enumerate(labels, start=1)]


@pytest.mark.parametrize('kind, labels', PREDEFINED.items())
@pytest.mark.parametrize('step', [1, -1], ids=['in-order', 'reversed'])
def test_a_predefined_kind_accepts_its_own_slots_with_times(kind, labels, step):
    frequency = MealFrequency(kind=kind, slots=_timed(labels)[::step])

    assert [slot.label for slot in frequency.slots] == labels
    assert [slot.position for slot in frequency.slots] == list(range(1, len(labels) + 1))
    assert [slot.starts_at for slot in frequency.slots] == [time(n + 6) for n in range(1, len(labels) + 1)]
    assert [slot.ends_at for slot in frequency.slots] == [time(n + 6, 30) for n in range(1, len(labels) + 1)]
    assert MealFrequency.model_validate(frequency.model_dump(mode='json')) == frequency


@pytest.mark.parametrize('kind, labels', PREDEFINED.items())
@pytest.mark.parametrize('wrong', ['label', 'position', 'extra', 'missing'])
def test_a_predefined_kind_refuses_another_label_position_or_count(kind, labels, wrong):
    slots = _timed(labels)

    if wrong == 'label':
        slots[0]['label'] = 'Brunch'
    elif wrong == 'position':
        slots[-1]['position'] = len(labels) + 1
    elif wrong == 'extra':
        slots.append({'label': labels[-1], 'position': len(labels) + 1})
    else:
        slots.pop()

    with pytest.raises(ValidationError) as raised:
        MealFrequency(kind=kind, slots=slots)

    _assert_rule(raised, InvalidMealFrequency)
