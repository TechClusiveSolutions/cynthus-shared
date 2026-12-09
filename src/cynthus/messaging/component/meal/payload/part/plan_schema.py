"""Schema 3 rules shared by the meal plan created, updated and deleted payloads"""

from typing import Any, Iterable

PLAN_SCHEMA_CADENCE = 3
"""The payload schema that describes a plan by cadence and schedules instead of frequency, series and horizon"""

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
