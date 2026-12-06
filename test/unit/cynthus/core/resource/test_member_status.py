"""MemberStatus unit tests for the Cynthus project"""

import pytest

from cynthus.core.resource import MemberStatus


def test_values():
    assert [member.value for member in MemberStatus] == ['active', 'revoked', 'left']


@pytest.mark.parametrize('value', ['active', 'revoked', 'left'])
def test_is_a_string_enum(value):
    assert MemberStatus(value) == value
    assert isinstance(MemberStatus(value), str)


@pytest.mark.parametrize('value', ['', 'unknown', None, 1])
def test_other_values_are_refused(value):
    with pytest.raises(ValueError):
        MemberStatus(value)
