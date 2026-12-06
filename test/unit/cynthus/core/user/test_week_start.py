"""WeekStart unit tests for the Cynthus project"""

import pytest

from cynthus.core.user import WeekStart


def test_values():
    assert [member.value for member in WeekStart] == ['sunday', 'monday']


def test_is_a_string_enum():
    assert WeekStart('sunday') is WeekStart.SUNDAY
    assert WeekStart.MONDAY == 'monday'


@pytest.mark.parametrize('week_start, weekday', [(WeekStart.SUNDAY, 6), (WeekStart.MONDAY, 0)])
def test_weekday_is_the_python_weekday(week_start, weekday):
    assert week_start.weekday == weekday


@pytest.mark.parametrize('value', ['tuesday', 'Sunday', '', None, 0])
def test_other_values_are_refused(value):
    with pytest.raises(ValueError):
        WeekStart(value)
