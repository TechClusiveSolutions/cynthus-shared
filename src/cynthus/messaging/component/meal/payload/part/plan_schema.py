"""Schema 3 rules shared by the meal plan created, updated and deleted payloads"""

from collections.abc import Mapping
from typing import Any, Iterable

from pydantic import TypeAdapter, ValidationError

PLAN_SCHEMA_CADENCE = 3
"""The payload schema that describes a plan by cadence and schedules instead of frequency, series and horizon"""

_SCHEMA_VERSION = TypeAdapter(int)
"""Reads a raw schema_version the way the payload field does, so '3' and 3.0 count as 3"""

RETIRED_PLAN_FIELDS = ('frequency', 'series_id', 'horizon')
"""The fields a payload of schema 3 or more must leave out"""


def check_plan_schema(payload: Any, required: Iterable[str]) -> None:
    """Raise ``ValueError`` when a payload of schema 3 or more misses a required field or sends a retired one"""

    if payload.schema_version < PLAN_SCHEMA_CADENCE:
        return

    for name in RETIRED_PLAN_FIELDS:
        if getattr(payload, name, None) is not None:
            raise ValueError(f'schema {PLAN_SCHEMA_CADENCE} no longer carries {name}; leave it out')

    if payload.cadence == 'custom' and payload.cycle_count is not None:
        raise ValueError('a custom cadence has no cycle_count; leave it out')

    for name in required:
        if getattr(payload, name) is None:
            raise ValueError(f'schema {PLAN_SCHEMA_CADENCE} needs {name}')


def refuse_retired_input(data: Any) -> Any:
    """Raise ``ValueError`` when raw input of schema 3 or more carries a retired field, even on a class that has no such field"""

    if isinstance(data, Mapping):
        try:
            version = _SCHEMA_VERSION.validate_python(data.get('schema_version'))
        except ValidationError:
            return data

        if version >= PLAN_SCHEMA_CADENCE:
            for name in RETIRED_PLAN_FIELDS:
                if data.get(name) is not None:
                    raise ValueError(f'schema {PLAN_SCHEMA_CADENCE} no longer carries {name}; leave it out')

    return data
