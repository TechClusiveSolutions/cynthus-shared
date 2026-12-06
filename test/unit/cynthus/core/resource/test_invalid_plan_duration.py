"""InvalidPlanDuration unit tests for the Cynthus project"""

import pytest

from cynthus.core.resource import InvalidPlanDuration


def test_is_a_value_error():
    assert issubclass(InvalidPlanDuration, ValueError)


def test_carries_its_message():
    with pytest.raises(InvalidPlanDuration, match='bad'):
        raise InvalidPlanDuration('bad')
