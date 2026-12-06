"""InvalidRecurrence unit tests for the Cynthus project"""

import pytest

from cynthus.core.resource import InvalidRecurrence


def test_is_a_value_error():
    assert issubclass(InvalidRecurrence, ValueError)


def test_carries_its_message():
    with pytest.raises(InvalidRecurrence, match='bad'):
        raise InvalidRecurrence('bad')
