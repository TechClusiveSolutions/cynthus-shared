"""YearlyDate unit tests for the Cynthus project (AC4)"""

import pytest
from pydantic import ValidationError

from cynthus.core.resource import InvalidScheduleDays, YearlyDate


@pytest.mark.parametrize('month, day', [(1, 1), (1, 31), (2, 29), (4, 30), (12, 31)])
def test_valid_dates_are_accepted(month, day):
    value = YearlyDate(month=month, day=day)

    assert (value.month, value.day) == (month, day)


@pytest.mark.parametrize('month, day', [(0, 1), (13, 1), (-1, 1), (4, 31), (2, 30), (1, 0), (1, 32), (1, -1)])
def test_dates_that_never_exist_are_refused(month, day):
    with pytest.raises(ValidationError) as raised:
        YearlyDate(month=month, day=day)

    assert isinstance(raised.value.errors()[0]['ctx']['error'], InvalidScheduleDays)


@pytest.mark.parametrize('values', [{}, {'month': 1}, {'day': 1}, {'month': None, 'day': 1}, {'month': 'May', 'day': 1}])
def test_missing_and_wrong_types_are_refused(values):
    with pytest.raises(ValueError):
        YearlyDate(**values)


def test_is_frozen():
    with pytest.raises(ValidationError):
        YearlyDate(month=1, day=1).day = 2
