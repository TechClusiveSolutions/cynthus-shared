"""MemberSource unit tests for the Cynthus project"""

import pytest

from cynthus.core.resource import MemberSource


def test_values():
    assert [member.value for member in MemberSource] == ['access_request', 'creator']


@pytest.mark.parametrize('value', ['access_request', 'creator'])
def test_is_a_string_enum(value):
    assert MemberSource(value) == value
    assert isinstance(MemberSource(value), str)


@pytest.mark.parametrize('value', ['', 'unknown', None, 1])
def test_other_values_are_refused(value):
    with pytest.raises(ValueError):
        MemberSource(value)
