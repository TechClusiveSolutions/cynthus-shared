"""InvalidMealFrequency unit tests for the Cynthus project"""

import pytest

from cynthus.core.resource import InvalidMealFrequency


def test_is_a_value_error():
    assert issubclass(InvalidMealFrequency, ValueError)


def test_carries_its_message():
    with pytest.raises(InvalidMealFrequency, match='bad'):
        raise InvalidMealFrequency('bad')
