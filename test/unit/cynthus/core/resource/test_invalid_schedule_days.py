"""InvalidScheduleDays unit tests for the Cynthus project"""

import pytest

from cynthus.core.resource import InvalidScheduleDays


def test_is_a_value_error():
    assert issubclass(InvalidScheduleDays, ValueError)


def test_carries_its_message():
    with pytest.raises(InvalidScheduleDays, match='bad'):
        raise InvalidScheduleDays('bad')
