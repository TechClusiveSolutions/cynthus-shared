"""InvalidPlanCadence unit tests for the Cynthus project"""

import pytest

from cynthus.core.resource import InvalidPlanCadence


def test_is_a_value_error():
    assert issubclass(InvalidPlanCadence, ValueError)


def test_carries_its_message():
    with pytest.raises(InvalidPlanCadence, match='bad'):
        raise InvalidPlanCadence('bad')
