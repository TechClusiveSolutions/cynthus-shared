# Meal Plan Signals (`public.meal.plan.*` and `internal.meal.plan.*`)

A **meal plan** is a workspace-scoped plan with a start date, an end date and a cadence (`daily`, `weekly`, `yearly` or `custom`). The meals of a plan are set by its schedules; see [schedule.md](schedule.md). Plans may be assembled manually or with Astri's assistance.

Plan roles, private plans and access requests follow ADR-015 in the `cynthus` repository. Dates on the wire are
`YYYY-MM-DD` UTC dates. Role values are the five plan roles: `plan_viewer`, `plan_contributor`, `plan_manager`,
`plan_admin` and `plan_super_admin` (the type `PlanRoleName` in `component/meal/payload/part/plan_role.py`).

Payload schema 2 of `created`, `updated` and `deleted` adds six optional fields: `workspace_id`, `owner_id`,
`created_by`, `frequency` (for example `{"kind": "three_a_day"}`), `visibility` (`workspace` or `private`) and
`series_id`. A schema 1 message still parses; its new fields are null. `cynthus-meal` (the meal module of
cynthus-core) publishes these three signals, and `cynthus-audit` also consumes them. `schema_version` has no
default on these three payloads: a schema 2 producer must send `2`. A schema 1 date must be at midnight; a
date and time with any other time is refused.

Payload schema 3 of `created`, `updated` and `deleted` describes a plan by cadence and schedules. It adds `cadence`
(`daily`, `weekly`, `yearly` or `custom`), `cycle_count` (1 or more, null for a custom cadence) and
`schedule_count` (0 or more). From schema 3 a payload must leave out `frequency`, `series_id` and `horizon` (a
value is refused with a plain sentence), `cadence` and `schedule_count` are required on `created` and `deleted`,
and both are optional on `updated`, where a changed field is listed in `updated_fields`. `horizon` is optional on
the class so a schema 3 `created` payload can leave it out; below schema 3 it is still required. `meal_count` and
`astri_assisted` stay as they are. The classes keep `frequency` and `series_id`, so a schema 1 or 2 message still
parses exactly as before. This release is breaking for consumers still on 0.21.0: their `created` class requires
`horizon`, so they cannot read a schema 3 `created` message, and they must upgrade with the producers. Schema 3
`updated` and `deleted` messages still parse on the older classes, which ignore the new fields.

Each access decision is also published as a `public.decision.event_request.*` signal and cached; the meal module
stores no decisions.

Reserved for the invitations sequence and not built: `public.meal.plan_invitation.sent`, `.answered` and
`.cancelled`; `public.meal.meal_invitation.sent`, `.answered` and `.cancelled`.

---

## `public.meal.plan.created`

**Signal class:** `PublicMealPlanCreatedSignal`
**Message class:** `MealPlanCreatedMessage`
**Payload class:** `MealPlanCreatedPayload`

**Emitted by:** `cynthus-meal`
**Consumed by:** `cynthus-analysis`, `cynthus-scheduler`, `cynthus-audit`

**When:** A new meal plan is persisted for a workspace.

### Payload fields

- `schema_version`
  - Type: `int`
  - Required: Yes
  - Default: none
  - Description: Payload schema version.
  - Example: `2`
- `observed_at`
  - Type: `datetime`
  - Required: No
  - Default: `utcnow()`
  - Description: Moment the plan was created.
  - Example: `"2026-06-09T09:00:00.000000+00:00"`
- `metadata`
  - Type: `dict`
  - Required: No
  - Default: `{}`
  - Description: Non-PII operational telemetry.
  - Example: `{}`
- `plan_id`
  - Type: `str`
  - Required: Yes
  - Default: none
  - Description: The identifier of the created meal plan.
  - Example: `"plan_01HXYZABC"`
- `horizon`
  - Type: `str`
  - Required: Yes below schema 3; refused from schema 3
  - Default: `null`
  - Description: The planning horizon. Replaced by `cadence` and the dates at schema 3.
  - Example: `"week"` or `"month"`
- `start_date`
  - Type: `date`
  - Required: Yes
  - Default: none
  - Description: The first date covered by the plan (ISO 8601).
  - Example: `"2026-06-09"`
- `end_date`
  - Type: `date`
  - Required: Yes
  - Default: none
  - Description: The last date covered by the plan (ISO 8601).
  - Example: `"2026-06-15"`
- `meal_count`
  - Type: `int`
  - Required: Yes
  - Default: none
  - Description: The number of meals scheduled within the plan.
  - Example: `14`
- `astri_assisted`
  - Type: `bool`
  - Required: Yes
  - Default: none
  - Description: Whether Astri assisted in assembling the plan.
  - Example: `true`

- `workspace_id`
  - Type: `str`
  - Required: No (schema 2)
  - Default: `null`
  - Description: The workspace of the plan.
  - Example: `"3e2d1c0b-9a8f-4e7d-8c6b-5a4f3e2d1c0b"`
- `owner_id`
  - Type: `str`
  - Required: No (schema 2)
  - Default: `null`
  - Description: The owner of the plan.
  - Example: `"a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d"`
- `created_by`
  - Type: `str`
  - Required: No (schema 2)
  - Default: `null`
  - Description: Who created the plan.
  - Example: `"a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d"`
- `frequency`
  - Type: `dict`
  - Required: No (schema 2; refused from schema 3)
  - Default: `null`
  - Description: The meal frequency.
  - Example: `{"kind": "three_a_day"}`
- `visibility`
  - Type: `str`, `workspace` or `private`
  - Required: No (schema 2)
  - Default: `null`
  - Description: Who may read the plan.
  - Example: `"workspace"`
- `series_id`
  - Type: `str`
  - Required: No (schema 2; refused from schema 3)
  - Default: `null`
  - Description: The recurrence series of the plan.
  - Example: `"5d6e7f80-9a1b-4c2d-8e3f-4a5b6c7d8e9f"`

- `cadence`
  - Type: `str`
  - Required: Yes (schema 3)
  - Default: `null`
  - Description: `daily`, `weekly`, `yearly` or `custom`.
  - Example: `"weekly"`
- `cycle_count`
  - Type: `int`
  - Required: No (schema 3)
  - Default: `null`
  - Description: The number of cycles of the plan (1 or more); null for a custom cadence.
  - Example: `8`
- `schedule_count`
  - Type: `int`
  - Required: Yes (schema 3)
  - Default: `null`
  - Description: The number of schedules of the plan (0 or more).
  - Example: `2`

### Wire example

```json
{
  "event_id": "aaaaaaaa-1111-0000-0000-000000000001",
  "event_type": "public.meal.plan.created",
  "lifecycle_action": "created",
  "correlation_id": "cccccccc-0000-0000-0000-000000000001",
  "organization_id": "org_01HXYZABC",
  "workspace_id": "ws_01HXYZ123",
  "actor_id": "usr_01HXYZDEF",
  "timestamp": "2026-06-09T09:00:00.000000+00:00",
  "payload": {
    "schema_version": 2,
    "observed_at": "2026-06-09T09:00:00.000000+00:00",
    "metadata": {},
    "plan_id": "plan_01HXYZABC",
    "workspace_id": "3e2d1c0b-9a8f-4e7d-8c6b-5a4f3e2d1c0b",
    "owner_id": "a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d",
    "created_by": "a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d",
    "frequency": {"kind": "three_a_day"},
    "visibility": "workspace",
    "series_id": "5d6e7f80-9a1b-4c2d-8e3f-4a5b6c7d8e9f",
    "horizon": "week",
    "start_date": "2026-06-09",
    "end_date": "2026-06-15",
    "meal_count": 14,
    "astri_assisted": true
  }
}
```

A schema 3 payload:

```json
{
  "schema_version": 3,
  "observed_at": "2026-06-09T09:00:00.000000+00:00",
  "metadata": {},
  "plan_id": "plan_01HXYZABC",
  "workspace_id": "3e2d1c0b-9a8f-4e7d-8c6b-5a4f3e2d1c0b",
  "owner_id": "a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d",
  "created_by": "a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d",
  "visibility": "workspace",
  "start_date": "2026-06-09",
  "end_date": "2026-08-02",
  "cadence": "weekly",
  "cycle_count": 8,
  "schedule_count": 2,
  "meal_count": 0,
  "astri_assisted": false
}
```

---

## `public.meal.plan.updated`

**Signal class:** `PublicMealPlanUpdatedSignal`
**Message class:** `MealPlanUpdatedMessage`
**Payload class:** `MealPlanUpdatedPayload`

**Emitted by:** `cynthus-meal`
**Consumed by:** `cynthus-analysis`, `cynthus-scheduler`, `cynthus-audit`

**When:** An existing meal plan is modified (e.g. meals added, removed, or rescheduled).

### Payload fields

- `schema_version`
  - Type: `int`
  - Required: Yes
  - Default: none
  - Description: Payload schema version.
  - Example: `2`
- `observed_at`
  - Type: `datetime`
  - Required: No
  - Default: `utcnow()`
  - Description: Moment the update occurred.
  - Example: `"2026-06-10T11:15:00.000000+00:00"`
- `metadata`
  - Type: `dict`
  - Required: No
  - Default: `{}`
  - Description: Non-PII operational telemetry.
  - Example: `{}`
- `plan_id`
  - Type: `str`
  - Required: Yes
  - Default: none
  - Description: The identifier of the modified meal plan.
  - Example: `"plan_01HXYZABC"`
- `updated_fields`
  - Type: `list[str]`
  - Required: Yes
  - Default: none
  - Description: The names of the plan attributes that changed. Consumers use this to decide whether to invalidate cached state.
  - Example: `["meal_count", "end_date"]`

- `workspace_id`
  - Type: `str`
  - Required: No (schema 2)
  - Default: `null`
  - Description: The workspace of the plan.
  - Example: `"3e2d1c0b-9a8f-4e7d-8c6b-5a4f3e2d1c0b"`
- `owner_id`
  - Type: `str`
  - Required: No (schema 2)
  - Default: `null`
  - Description: The owner of the plan.
  - Example: `"a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d"`
- `created_by`
  - Type: `str`
  - Required: No (schema 2)
  - Default: `null`
  - Description: Who created the plan.
  - Example: `"a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d"`
- `frequency`
  - Type: `dict`
  - Required: No (schema 2; refused from schema 3)
  - Default: `null`
  - Description: The meal frequency.
  - Example: `{"kind": "three_a_day"}`
- `visibility`
  - Type: `str`, `workspace` or `private`
  - Required: No (schema 2)
  - Default: `null`
  - Description: Who may read the plan.
  - Example: `"workspace"`
- `series_id`
  - Type: `str`
  - Required: No (schema 2; refused from schema 3)
  - Default: `null`
  - Description: The recurrence series of the plan.
  - Example: `"5d6e7f80-9a1b-4c2d-8e3f-4a5b6c7d8e9f"`

- `cadence`
  - Type: `str`
  - Required: No (schema 3)
  - Default: `null`
  - Description: `daily`, `weekly`, `yearly` or `custom`.
  - Example: `"weekly"`
- `cycle_count`
  - Type: `int`
  - Required: No (schema 3)
  - Default: `null`
  - Description: The number of cycles of the plan (1 or more); null for a custom cadence.
  - Example: `8`
- `schedule_count`
  - Type: `int`
  - Required: No (schema 3)
  - Default: `null`
  - Description: The number of schedules of the plan (0 or more).
  - Example: `2`

### Wire example

```json
{
  "event_id": "bbbbbbbb-2222-0000-0000-000000000002",
  "event_type": "public.meal.plan.updated",
  "lifecycle_action": "updated",
  "correlation_id": "cccccccc-0000-0000-0000-000000000002",
  "organization_id": "org_01HXYZABC",
  "workspace_id": "ws_01HXYZ123",
  "actor_id": "usr_01HXYZDEF",
  "timestamp": "2026-06-10T11:15:00.000000+00:00",
  "payload": {
    "schema_version": 2,
    "observed_at": "2026-06-10T11:15:00.000000+00:00",
    "metadata": {},
    "plan_id": "plan_01HXYZABC",
    "workspace_id": "3e2d1c0b-9a8f-4e7d-8c6b-5a4f3e2d1c0b",
    "owner_id": "a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d",
    "created_by": "a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d",
    "frequency": {"kind": "three_a_day"},
    "visibility": "workspace",
    "series_id": "5d6e7f80-9a1b-4c2d-8e3f-4a5b6c7d8e9f",
    "updated_fields": ["meal_count", "end_date"]
  }
}
```

---

## `public.meal.plan.deleted`

**Signal class:** `PublicMealPlanDeletedSignal`
**Message class:** `MealPlanDeletedMessage`
**Payload class:** `MealPlanDeletedPayload`

**Emitted by:** `cynthus-meal`
**Consumed by:** `cynthus-analysis`, `cynthus-scheduler`, `cynthus-audit`

**When:** A meal plan is removed from a workspace.

**Purpose:** Instructs `cynthus-scheduler` to drop any scheduled suggestion deliveries associated with the plan, and notifies `cynthus-analysis` to evict the plan from its working state.

### Payload fields

- `schema_version`
  - Type: `int`
  - Required: Yes
  - Default: none
  - Description: Payload schema version.
  - Example: `2`
- `observed_at`
  - Type: `datetime`
  - Required: No
  - Default: `utcnow()`
  - Description: Moment the deletion occurred.
  - Example: `"2026-06-11T08:00:00.000000+00:00"`
- `metadata`
  - Type: `dict`
  - Required: No
  - Default: `{}`
  - Description: Non-PII operational telemetry.
  - Example: `{}`
- `plan_id`
  - Type: `str`
  - Required: Yes
  - Default: none
  - Description: The identifier of the removed meal plan.
  - Example: `"plan_01HXYZABC"`

- `workspace_id`
  - Type: `str`
  - Required: No (schema 2)
  - Default: `null`
  - Description: The workspace of the plan.
  - Example: `"3e2d1c0b-9a8f-4e7d-8c6b-5a4f3e2d1c0b"`
- `owner_id`
  - Type: `str`
  - Required: No (schema 2)
  - Default: `null`
  - Description: The owner of the plan.
  - Example: `"a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d"`
- `created_by`
  - Type: `str`
  - Required: No (schema 2)
  - Default: `null`
  - Description: Who created the plan.
  - Example: `"a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d"`
- `frequency`
  - Type: `dict`
  - Required: No (schema 2; refused from schema 3)
  - Default: `null`
  - Description: The meal frequency.
  - Example: `{"kind": "three_a_day"}`
- `visibility`
  - Type: `str`, `workspace` or `private`
  - Required: No (schema 2)
  - Default: `null`
  - Description: Who may read the plan.
  - Example: `"workspace"`
- `series_id`
  - Type: `str`
  - Required: No (schema 2; refused from schema 3)
  - Default: `null`
  - Description: The recurrence series of the plan.
  - Example: `"5d6e7f80-9a1b-4c2d-8e3f-4a5b6c7d8e9f"`

- `cadence`
  - Type: `str`
  - Required: Yes (schema 3)
  - Default: `null`
  - Description: `daily`, `weekly`, `yearly` or `custom`.
  - Example: `"weekly"`
- `cycle_count`
  - Type: `int`
  - Required: No (schema 3)
  - Default: `null`
  - Description: The number of cycles of the plan (1 or more); null for a custom cadence.
  - Example: `8`
- `schedule_count`
  - Type: `int`
  - Required: Yes (schema 3)
  - Default: `null`
  - Description: The number of schedules of the plan (0 or more).
  - Example: `2`

### Wire example

```json
{
  "event_id": "cccccccc-3333-0000-0000-000000000003",
  "event_type": "public.meal.plan.deleted",
  "lifecycle_action": "deleted",
  "correlation_id": "cccccccc-0000-0000-0000-000000000003",
  "organization_id": "org_01HXYZABC",
  "workspace_id": "ws_01HXYZ123",
  "actor_id": "usr_01HXYZDEF",
  "timestamp": "2026-06-11T08:00:00.000000+00:00",
  "payload": {
    "schema_version": 2,
    "observed_at": "2026-06-11T08:00:00.000000+00:00",
    "metadata": {},
    "plan_id": "plan_01HXYZABC",
    "workspace_id": "3e2d1c0b-9a8f-4e7d-8c6b-5a4f3e2d1c0b",
    "owner_id": "a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d",
    "created_by": "a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d",
    "frequency": {"kind": "three_a_day"},
    "visibility": "workspace",
    "series_id": "5d6e7f80-9a1b-4c2d-8e3f-4a5b6c7d8e9f"
  }
}
```

---

## `public.meal.plan.requested`

**Signal class:** `PublicMealPlanRequestedSignal`
**Message class:** `MealPlanRequestedMessage`
**Payload class:** `MealPlanRequestedPayload`

**Emitted by:** `cynthus-core-api`
**Consumed by:** `cynthus-meal`, `cynthus-audit`

**When:** A caller asks the meal module to create, get, list, update or delete a plan, a template or a schedule, or to request, answer, change, revoke or leave a plan role. The caller token travels as a message property.

### Payload fields

Every payload also has `schema_version` (default 1), `observed_at` and `metadata`.

- `operation`: one of `create`, `get`, `list`, `update`, `delete`, `template_create`, `template_get`, `template_list`, `template_update`, `template_delete`, `template_from_plan`, `plan_from_template`, `access_request`, `access_answer`, `access_change`, `access_revoke`, `access_leave`, `members_list`, `create_schedule`, `get_schedule`, `list_schedules`, `update_schedule`, `delete_schedule`.
- `plan_id`: the plan, template or request the operation is about; null for create and list.
- `schedule_id`: the schedule a schedule operation is about; null otherwise (schema 2).
- `filters`: narrows a list; empty by default.
- `data`: the fields to create or change with; empty by default.

The five schedule operations need `schema_version` 2 or more (the default stays 1, so a plan caller is unchanged) and a
`plan_id`. `get_schedule`, `update_schedule` and `delete_schedule` also need a `schedule_id`; `create_schedule` and
`update_schedule` need non-empty `data`. A request that breaks one of these is refused with a plain sentence. Only `get_schedule`,
`update_schedule` and `delete_schedule` accept a `schedule_id`; every other operation, including `create_schedule` and
`list_schedules`, refuses it. At schema 3 a plan payload with a `custom` cadence refuses a `cycle_count`.

---

## `public.meal.plan.responded`

**Signal class:** `PublicMealPlanRespondedSignal`
**Message class:** `MealPlanRespondedMessage`
**Payload class:** `MealPlanRespondedPayload`

**Emitted by:** `cynthus-meal`
**Consumed by:** `cynthus-core-api`, `cynthus-audit`

**When:** The meal module answers a request, under the same correlation id.

### Payload fields

Every payload also has `schema_version` (default 1), `observed_at` and `metadata`.

- `operation`: the operation that was requested.
- `status`: 200, 201 or 204 when it worked; 401, 403, 404, 409, 422, 502 or 503 when it did not.
- `result`: the plan, template, member or list; null on failure.
- `error`: the named error and a plain-sentence message; null on success.

---

## `public.meal.plan.access_requested`

**Signal class:** `PublicMealPlanAccessRequestedSignal`
**Message class:** `MealPlanAccessRequestedMessage`
**Payload class:** `MealPlanAccessRequestedPayload`

**Emitted by:** `cynthus-meal`
**Consumed by:** `cynthus-core-api`, `cynthus-notification`, `cynthus-audit`

**When:** A member asks for a role on a plan. The request is pending for 5 days.

### Payload fields

Every payload also has `schema_version` (default 1), `observed_at` and `metadata`.

- `request_id`, `event_request_id`, `plan_id`, `workspace_id`, `requestor_id`: ids.
- `requested_role`: a plan role.
- `expires_at`: UTC date and time the request expires unanswered.

---

## `public.meal.plan.access_answered`

**Signal class:** `PublicMealPlanAccessAnsweredSignal`
**Message class:** `MealPlanAccessAnsweredMessage`
**Payload class:** `MealPlanAccessAnsweredPayload`

**Emitted by:** `cynthus-meal`
**Consumed by:** `cynthus-core-api`, `cynthus-notification`, `cynthus-audit`

**When:** An access request is allowed, denied or expires. An allowed request has granted the role.

### Payload fields

Every payload also has `schema_version` (default 1), `observed_at` and `metadata`.

- `request_id`, `event_request_id`, `plan_id`, `workspace_id`, `requestor_id`: ids.
- `status`: `allowed`, `denied` or `expired`.
- `role`: the plan role that was asked for.
- `decided_by`: who answered; null when the request expired.

---

## `public.meal.plan.access_changed`

**Signal class:** `PublicMealPlanAccessChangedSignal`
**Message class:** `MealPlanAccessChangedMessage`
**Payload class:** `MealPlanAccessChangedPayload`

**Emitted by:** `cynthus-meal`
**Consumed by:** `cynthus-core-api`, `cynthus-notification`, `cynthus-audit`

**When:** A member's role on a plan is changed.

### Payload fields

Every payload also has `schema_version` (default 1), `observed_at` and `metadata`.

- `plan_id`, `workspace_id`, `user_id`, `changed_by`: ids.
- `previous_role` and `role`: plan roles before and after.

---

## `public.meal.plan.access_revoked`

**Signal class:** `PublicMealPlanAccessRevokedSignal`
**Message class:** `MealPlanAccessRevokedMessage`
**Payload class:** `MealPlanAccessRevokedPayload`

**Emitted by:** `cynthus-meal`
**Consumed by:** `cynthus-core-api`, `cynthus-notification`, `cynthus-audit`

**When:** A member's role on a plan ends. Access ends at once.

### Payload fields

Every payload also has `schema_version` (default 1), `observed_at` and `metadata`.

- `plan_id`, `workspace_id`, `user_id`, `revoked_by`: ids; `revoked_by` is the member when they left.
- `role`: the plan role that ended.
- `reason`: `revoked` or `left`.

---

## `internal.meal.plan.access_expiry_due`

**Signal class:** `InternalMealPlanAccessExpiryDueSignal`
**Message class:** `MealPlanAccessExpiryDueMessage`
**Payload class:** `MealPlanDuePayload`

**Emitted by:** `cynthus-scheduler`
**Consumed by:** `cynthus-meal`

**When:** Once a day. The meal module expires the pending access requests past their 5 days.

### Payload fields

Every payload also has `schema_version` (default 1), `observed_at` and `metadata`.

- `due_on`: the UTC date of the tick.
