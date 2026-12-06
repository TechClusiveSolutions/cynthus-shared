"""User week_start unit tests for the Cynthus project"""

import pytest
from pydantic import ValidationError

from cynthus.core.resource import WeekStart
from cynthus.core.user import User


def _user(**changes):
    return User(first_name='John', last_name='Doe', email='John.Doe@example.com', **changes)


def test_week_start_defaults_to_monday():
    assert _user().week_start == WeekStart.MONDAY


@pytest.mark.parametrize('value, expected', [
    ('sunday', WeekStart.SUNDAY), ('monday', WeekStart.MONDAY), (WeekStart.SUNDAY, WeekStart.SUNDAY),
])
def test_week_start_accepts_sunday_or_monday(value, expected):
    assert _user(week_start=value).week_start == expected


@pytest.mark.parametrize('value', ['tuesday', 'saturday', '', None, 0, 6])
def test_week_start_refuses_anything_else(value):
    with pytest.raises(ValidationError):
        _user(week_start=value)


def test_week_start_is_serialized_as_text():
    assert _user(week_start='sunday').model_dump(mode='json')['week_start'] == 'sunday'
