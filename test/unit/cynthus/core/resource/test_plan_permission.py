"""PlanPermission unit tests for the Cynthus project"""

import pytest

from cynthus.core.resource import PlanPermission


def test_values():
    assert [member.value for member in PlanPermission] == ['read', 'write', 'manage', 'grant']


@pytest.mark.parametrize('value', ['read', 'write', 'manage', 'grant'])
def test_is_a_string_enum(value):
    assert PlanPermission(value) == value
    assert isinstance(PlanPermission(value), str)


@pytest.mark.parametrize('value', ['', 'unknown', None, 1])
def test_other_values_are_refused(value):
    with pytest.raises(ValueError):
        PlanPermission(value)
