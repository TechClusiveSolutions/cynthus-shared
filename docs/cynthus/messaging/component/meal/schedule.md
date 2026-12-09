# Meal Schedule Signals (`public.meal.schedule.*`)

A **meal schedule** belongs to a meal plan and says which meals happen on which days, for whom and where. A plan has
zero or more schedules, kept in order by `position`. The three signals below are facts published by `cynthus-meal`
(the meal module of cynthus-core) when a schedule is created, changed or removed. They carry ids and the
configuration kind only, with no schedule name, email, days or slots; a consumer that needs more asks the meal
module. Requests about schedules travel on `public.meal.plan.requested` (see [plan.md](plan.md)).

All three payloads are schema 1. `schema_version` has no default: a producer must send `1`. Unknown fields are
ignored.

By convention `configuration_kind` is one of the `MealFrequencyKind` values (the payload does not validate it): `breakfast_only`, `lunch_only`, `one_a_day`,
`two_a_day`, `breakfast_and_dinner`, `three_a_day`, `three_and_snacks` and `custom`.

The meal module fills the required payload fields (`workspace_id`, `configuration_kind`, `attendee_ids` as a list and
`position`) from the schedule resource, not from the optional fields of the core event data.

---

## `public.meal.schedule.created`

**Signal class:** `PublicMealScheduleCreatedSignal`
**Message class:** `MealScheduleCreatedMessage`
**Payload class:** `MealScheduleCreatedPayload`

**Emitted by:** `cynthus-meal`
**Consumed by:** `cynthus-analysis`, `cynthus-scheduler`, `cynthus-audit`

**When:** A schedule is added to a plan.

### Payload fields

Every payload also has `observed_at` and `metadata`.

- `schema_version`
  - Type: `int`
  - Required: Yes
  - Default: none
  - Description: Payload schema version.
  - Example: `1`
- `schedule_id`
  - Type: `str`
  - Required: Yes
  - Default: none
  - Description: The identifier of the created schedule.
  - Example: `"9d8c7b6a-5f4e-4d3c-8b2a-1f0e9d8c7b6a"`
- `plan_id`
  - Type: `str`
  - Required: Yes
  - Default: none
  - Description: The plan the schedule belongs to.
  - Example: `"7c1f0e2a-3b4d-4e5f-8a9b-0c1d2e3f4a5b"`
- `workspace_id`
  - Type: `str`
  - Required: Yes
  - Default: none
  - Description: The workspace of the plan.
  - Example: `"3e2d1c0b-9a8f-4e7d-8c6b-5a4f3e2d1c0b"`
- `configuration_kind`
  - Type: `str`
  - Required: Yes
  - Default: none
  - Description: The meal frequency kind of the schedule.
  - Example: `"three_a_day"`
- `attendee_ids`
  - Type: `list[str]`
  - Required: No
  - Default: `[]`
  - Description: The users the schedule is for.
  - Example: `["b2c3d4e5-f6a7-4b8c-9d0e-1f2a3b4c5d6e"]`
- `place_id`
  - Type: `str`
  - Required: No
  - Default: `null`
  - Description: The place the meals happen at.
  - Example: `"d4e5f6a7-b8c9-4d0e-8f1a-2b3c4d5e6f7a"`
- `position`
  - Type: `int`
  - Required: Yes
  - Default: none
  - Description: The place of the schedule among the schedules of the plan, from 1.
  - Example: `1`

### Wire example

```json
{
  "event_type": "public.meal.schedule.created",
  "lifecycle_action": "created",
  "payload": {
    "schema_version": 1,
    "schedule_id": "9d8c7b6a-5f4e-4d3c-8b2a-1f0e9d8c7b6a",
    "plan_id": "7c1f0e2a-3b4d-4e5f-8a9b-0c1d2e3f4a5b",
    "workspace_id": "3e2d1c0b-9a8f-4e7d-8c6b-5a4f3e2d1c0b",
    "configuration_kind": "three_a_day",
    "attendee_ids": ["b2c3d4e5-f6a7-4b8c-9d0e-1f2a3b4c5d6e"],
    "place_id": null,
    "position": 1
  }
}
```

The envelope fields (`event_id`, `correlation_id`, `organization_id`, `workspace_id`, `actor_id` and `timestamp`)
are as in the plan signals.

---

## `public.meal.schedule.updated`

**Signal class:** `PublicMealScheduleUpdatedSignal`
**Message class:** `MealScheduleUpdatedMessage`
**Payload class:** `MealScheduleUpdatedPayload`

**Emitted by:** `cynthus-meal`
**Consumed by:** `cynthus-analysis`, `cynthus-scheduler`, `cynthus-audit`

**When:** A schedule is changed.

### Payload fields

Every payload also has `schema_version` (required, `1`), `observed_at` and `metadata`.

- `schedule_id`, `plan_id`, `workspace_id`: ids. Required.
- `updated_fields`: the names of the schedule attributes that changed. Required, at least one.
- `configuration_kind`, `attendee_ids`, `place_id`, `position`: the new value of each one that changed; null when it did not change. `position` is 1 or more.

### Wire example

```json
{
  "event_type": "public.meal.schedule.updated",
  "lifecycle_action": "updated",
  "payload": {
    "schema_version": 1,
    "schedule_id": "9d8c7b6a-5f4e-4d3c-8b2a-1f0e9d8c7b6a",
    "plan_id": "7c1f0e2a-3b4d-4e5f-8a9b-0c1d2e3f4a5b",
    "workspace_id": "3e2d1c0b-9a8f-4e7d-8c6b-5a4f3e2d1c0b",
    "updated_fields": ["position"],
    "position": 2
  }
}
```

---

## `public.meal.schedule.deleted`

**Signal class:** `PublicMealScheduleDeletedSignal`
**Message class:** `MealScheduleDeletedMessage`
**Payload class:** `MealScheduleDeletedPayload`

**Emitted by:** `cynthus-meal`
**Consumed by:** `cynthus-analysis`, `cynthus-scheduler`, `cynthus-audit`

**When:** A schedule is removed from a plan.

### Payload fields

Every payload also has `schema_version` (required, `1`), `observed_at` and `metadata`.

- `schedule_id`, `plan_id`, `workspace_id`: ids. Required.

### Wire example

```json
{
  "event_type": "public.meal.schedule.deleted",
  "lifecycle_action": "deleted",
  "payload": {
    "schema_version": 1,
    "schedule_id": "9d8c7b6a-5f4e-4d3c-8b2a-1f0e9d8c7b6a",
    "plan_id": "7c1f0e2a-3b4d-4e5f-8a9b-0c1d2e3f4a5b",
    "workspace_id": "3e2d1c0b-9a8f-4e7d-8c6b-5a4f3e2d1c0b"
  }
}
```
