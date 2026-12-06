# Meal plans (`cynthus.core.resource`, issue 163)

The shared model of a meal plan, its members and its access requests, used by the meal module and its tests. The decisions are in ADR-015 and the meal plans design (`docs/features/meal-plans.md` in the `cynthus` repository). This package holds the data and the rules that need nothing but the data; storage, `PlanAccess` and routes live in cynthus-core.

---

## A plan

A `MealPlan` is a `WorkspaceResource` (so it has `id_`, `workspace` and the soft delete fields) with:

- `name`, 1 to 100 characters;
- `owner_id` and `created_by`;
- `duration` (`PlanDuration`) and `frequency` (`MealFrequency`);
- `start_date` and `end_date`. Leave `end_date` out and it is derived from the duration; give it and it must equal the derived date;
- `week_start` (`WeekStart`, default `monday`): the owner's setting when the plan was made, stored with the plan. A `week` plan must start on that day;
- `visibility` (`PlanVisibility`: `workspace`, the default, or `private`);
- `recurrence` (`PlanRecurrence`, default no repeat), checked against `start_date`;
- `series_id`, `series_index` (0 or more) and `place_id`, all optional.

A plan validates assignment: setting `start_date`, `duration`, `week_start` or `recurrence` runs the checks again, and a derived `end_date` follows a new start or duration. An `end_date` given when the plan is built must still match. `model_copy(update=...)` skips validation, so S4 rebuilds a changed plan with `MealPlan.model_validate(...)`.

A `MealPlanTemplate` has the name, owner, creator, duration, frequency, visibility and place of a plan, and no dates or recurrence.

```python
plan = MealPlan(name='December', workspace=workspace, owner_id=user.id_, created_by=user.id_,
                duration=PlanDuration(kind='month'), frequency=MealFrequency(kind='three_a_day'),
                start_date=date(2026, 12, 15))
plan.end_date                      # 2027-01-14
```

---

## Week start

`WeekStart` is `sunday` or `monday`, and `WeekStart.weekday` is the Python weekday (6 or 0). Every `User` has `week_start`, `monday` by default (ISO 8601); a person changes it in their settings. `WeekStart` lives in `cynthus.core.user` and is also exported from `cynthus.core.resource`.

---

## Durations

`PlanDuration` has a `kind` (`PlanDurationKind`) and `days`. `end_date(start)` is the inclusive last day.

- `week`: 7 days.
- `month`: the day before the same day of the next month (15 February ends 14 March). When that day does not exist, the plan ends on the last day of the next month (31 January ends 28 February, or 29 in a leap year).
- `year`: the same rule a year on (29 February ends 28 February of the next year).
- `custom`: `days`, a strict integer from 1 to 366 (1 day ends on the start day).

`days` is required for `custom` and refused for the others. A bad duration raises `InvalidPlanDuration`.

Week, month and year are standard and free in the basic tier. `custom` is an advanced feature: `is_advanced` is true and `required_feature` is `MealPlanFeature.CUSTOM_DURATION`. `MealPlanFeature` also has `custom_interval`. The meal module enforces these through the entitlements lookup of cynthus#95; this package only marks them. A plan of one day or two weeks is a custom duration of 1 or 14 days.

---

## Frequency and slots

`MealFrequency` has a `kind` (`MealFrequencyKind`) and `slots` (`MealSlot`). Its wire form is `{"kind": ..., "slots": [...]}`; for a predefined kind `{"kind": "three_a_day"}` is enough.

The predefined kinds fill their own slots, with no times of day:

- `one_a_day`: Dinner
- `two_a_day`: Lunch, Dinner
- `three_a_day`: Breakfast, Lunch, Dinner
- `three_and_snacks`: Breakfast, Snack, Lunch, Snack, Dinner

`slots` is a tuple, so a frequency is hashable. A predefined kind given other slots is refused. A `custom` frequency needs 1 to 48 slots whose positions run from 1 to the number of slots with no gaps or repeats; they are kept sorted by position.

A `MealSlot` has a `label` (1 to 50 characters after stripping, never blank), a `position` (a strict integer, 1 or more) and an optional `time_of_day`, read from and written as `HH:MM` text; seconds are refused. A bad frequency or slot raises `InvalidMealFrequency`.

---

## Recurrence

`PlanRecurrence` has a `kind` (`RecurrenceKind`: `none` or `repeat`), `until` and `count`. `validate_for(start)` raises `InvalidRecurrence` unless:

- a `repeat` has exactly one of `until` and `count`;
- `count` is 1 to 100;
- `until` is not before `start`;
- `none` has neither.

`MealPlan` calls it with its `start_date`. Custom recurrence intervals are not built.

---

## Roles and permissions

`PlanPermission` is `read`, `write`, `manage` or `grant`. `PlanRole` is ordered from least to most, and its values equal the messaging `PlanRoleName`:

- `plan_viewer`: read
- `plan_contributor`: read and write
- `plan_manager`: read, write and manage
- `plan_admin`: all four
- `plan_super_admin`: all four

Each role has `rank` (0 to 4; roles compare by it, and comparing with anything else raises `TypeError`), `permissions`, `can(permission)` and `grant_ceiling`: none for the viewer, contributor and manager, and the role itself for the admin and super admin. `may_grant(target)` is true when the target's rank is at most the ceiling, so an admin may grant up to admin and a super admin any role.

---

## The access rule

Owners are not a role. `PlanAccessRule(is_plan_owner, is_workspace_owner, role)` answers for one person on one plan:

- `is_owner`: either kind of owner.
- `can(permission)`: owners always; anyone else by their role.
- `can_read_private`: an owner or anyone with a role.
- `can_delete`: owners only.
- `can_transfer`: the plan owner only.
- `may_grant(target)`: owners any role; anyone else by their role.

`plan.access_rule(user_id, workspace_owner_id, role)` builds it: the plan owner is `plan.owner_id`, and the workspace owner comes from the token's `workspace_owner_id` claim. `PlanAccess` in cynthus-core builds on it.

---

## Members and access requests

A `MealPlanMember` holds `plan_id` (not the plan), `user_id`, `role`, `source` (`MemberSource`: `access_request` or `creator`), `granted_by`, `status` (`MemberStatus`: `active`, the default, `revoked` or `left`) and `created_at`.

A `MealPlanAccessRequest` holds `plan_id`, `requestor_id`, `requested_role`, `status`, `created_at`, `expires_at`, `decided_by`, `subject_type` (default `plan`) and `subject_id` (default the plan id). `expires_at` defaults to `created_at` plus `ACCESS_REQUEST_LIFETIME` (5 days).

`AccessRequestStatus` is `pending`, `allowed`, `denied` or `expired`. `is_open` is true for `pending`, and `can_move_to(status)` is true only from `pending` to another status. The decision on a request reuses `EventRequest`, `EventRequestDecision` and `DecisionCondition`; there are no new answer reasons.

---

## Events and the service

`MealService` has the id `10000000-1000-1000-1000-100000000006`, the name `Meal` and the domain `core`. It builds `MealEvent` and `MealEventRequest`. The events, each with a data model that refuses extra fields and holds ids as strings, with no names or emails:

- `MealPlanCreatedEvent`, `MealPlanUpdatedEvent`, `MealPlanDeletedEvent`: their data has the fields of the v0.20.0 schema 2 plan payloads, without `schema_version`.
- `MealPlanMemberCreatedEvent`, `MealPlanMemberUpdatedEvent`, `MealPlanMemberDeletedEvent`.
- `MealPlanAccessRequestCreatedEvent`, `MealPlanAccessRequestUpdatedEvent`, `MealPlanAccessRequestDeletedEvent`.

---

## The workspace owner claim (D12)

An access token may carry `workspace_owner_id`, the owner of the token's workspace. `TokenIssuer.issue` and `issue_token` take `workspace_owner_id=None` and write it as a string only when it is given. `TokenVerifier` reads it into `TokenClaims.workspace_owner_id` only when it is a JSON string holding a UUID in the canonical hyphenated form; anything else is None, and a token without it still verifies. Auth fills the claim (cynthus-trust, S3).

---

## Test support

`cynthus.core.test.factory` has `MealPlanFactory` (a week plan from Monday 7 December 2026, three meals a day, owned by the workspace owner), `MealPlanTemplateFactory`, `MealPlanMemberFactory`, `MealPlanAccessRequestFactory`, `MealServiceFactory`, `MealEventFactory`, `MealEventRequestFactory` and a factory for each of the nine events. `cynthus.core.test.fixture` has a fixture for each, named in snake case (`meal_plan`, `meal_plan_created_event`).
