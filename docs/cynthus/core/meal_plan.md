# Meal plans (`cynthus.core.resource`, issues 163 and 202)

The shared model of a meal plan, its schedules, its members and its access requests, used by the meal module and its tests. The decisions are in ADR-015 (with Amendment 1) and the meal plans design (`docs/features/meal-plans.md` in the `cynthus` repository). This package holds the data and the rules that need nothing but the data; storage, `PlanAccess` and routes live in cynthus-core.

A plan says how often and how long. A schedule, inside one plan, says who, when and where.

---

## A plan

A `MealPlan` is a `WorkspaceResource` (so it has `id_`, `workspace` and the soft delete fields) with:

- `name`, 1 to 100 characters;
- `owner_id` and `created_by`;
- `start_date` and `end_date`, both required and both included; the end is on or after the start;
- `cadence` (`PlanCadence`), required;
- `visibility` (`PlanVisibility`: `workspace`, the default, or `private`).

`cycle_count` is computed from the cadence and the dates, and is written by `model_dump`. `required_features` is the set of advanced features the plan needs.

A plan validates assignment, and a refused assignment leaves it as it was. When moving both dates, assign them in the order that keeps the end on or after the start. `model_copy(update=...)` skips validation, so rebuild a changed plan with `MealPlan.model_validate(...)`.

```python
plan = MealPlan(name='Lunches', workspace=workspace, owner_id=user.id_, created_by=user.id_,
                start_date=date(2027, 4, 6), end_date=date(2027, 5, 31), cadence=PlanCadence.WEEKLY)
plan.cycle_count                   # 8
```

---

## Cadence

`PlanCadence` is `daily`, `weekly`, `yearly` or `custom`. `cycles(start, end)` counts the cycles:

- `daily`: the days from start to end, both included.
- `weekly`: cycles of 7 days counted from the start date, a last partial week included. A weekly plan may start on any day.
- `yearly`: the anniversaries of the start (the start is the first) on or before the end. The anniversary of 29 February is 28 February in a year with no 29 February.
- `custom`: None, until entitlements define a custom cycle.

An end before the start raises `InvalidPlanCadence`.

---

## Advanced features

The subscription level controls these (cynthus#95). The model accepts them and reports them; the meal module refuses them until entitlements exist.

- `MealPlanFeature.CUSTOM_CADENCE`: a `custom` cadence (`PlanCadence.is_advanced`, `required_feature`).
- `MealPlanFeature.EXTENDED_SPAN`: a plan longer than 5 years (from 2027-01-01, an end after 2031-12-31).
- `MealPlanFeature.CUSTOM_SCHEDULE`: a schedule with a `custom` configuration.

---

## A schedule

A `MealSchedule` is a `WorkspaceResource` with:

- `plan_id`: the one plan it is in. A plan does not list its schedules;
- `name`, 1 to 100 characters;
- `configuration` (`MealFrequency`): the meals of a day;
- `days` (`ScheduleDays`);
- `attendee_ids`: workspace user ids, at most 200, none repeated. There are no guests;
- `place_id`, optional;
- `position`, 1 or more.

`validate_for(cadence)` checks the days against the cadence of the plan. The schedule does not hold its plan, so the caller runs this check.

```python
lunch = MealFrequency(kind='lunch_only', slots=(MealSlot(label='Lunch', position=1,
                                                    starts_at='12:00', ends_at='13:00'),))
schedule = MealSchedule(name='Office lunch', workspace=workspace, plan_id=plan.id_, configuration=lunch,
                        days=ScheduleDays(weekdays=(0, 1, 2, 3, 4)), attendee_ids=(jill.id_, jack.id_),
                        position=1)
schedule.validate_for(plan.cadence)
```

---

## Schedule days

`ScheduleDays` has `weekdays` (0 Monday to 6 Sunday), `yearly_dates` (`YearlyDate(month, day)`, 29 February allowed) and `rule` (1 to 200 characters). Repeats are refused and the values are kept sorted. `validate_for(cadence)` requires:

- `daily`: weekdays only; none means every day.
- `weekly`: 1 to 7 weekdays and nothing else.
- `yearly`: 1 or more yearly dates and nothing else.
- `custom`: a rule and nothing else.

A bad value or combination raises `InvalidScheduleDays`.

---

## Configurations, frequency and slots

`MealFrequency` has a `kind` (`MealFrequencyKind`) and `slots` (`MealSlot`). Its wire form is `{"kind": ..., "slots": [...]}`; for a predefined kind `{"kind": "three_a_day"}` is enough.

`STANDARD_CONFIGURATIONS` holds the seven predefined kinds as `MealScheduleConfiguration` (`kind`, `name`, `slots`), in this order, all free:

- `breakfast_only`, "Breakfast only": Breakfast
- `lunch_only`, "Lunch only": Lunch
- `one_a_day`, "One meal a day": Dinner
- `two_a_day`, "Two meals a day": Lunch, Dinner
- `breakfast_and_dinner`, "Breakfast and dinner": Breakfast, Dinner
- `three_a_day`, "Three meals a day": Breakfast, Lunch, Dinner
- `three_and_snacks`, "Three meals and snacks": Breakfast, Snack, Lunch, Snack, Dinner

`configuration_for(kind)` returns the entry of a predefined kind, and None for `custom`.

A predefined kind fixes the labels and positions of its slots. Times are free: it may be given its own slots with `starts_at` and `ends_at`, and other labels or positions are refused. A `custom` frequency needs 1 to 48 slots whose positions run from 1 to the number of slots with no gaps or repeats; they are kept sorted by position.

A `MealSlot` has a `label` (1 to 50 characters after stripping), a `position` (a strict integer, 1 or more) and optional `starts_at` and `ends_at`, read from and written as `HH:MM` text; seconds and time zones are refused. `ends_at` needs `starts_at` and is after it on the same day, so there are no overnight windows. A bad frequency or slot raises `InvalidMealFrequency`.

---

## Templates

A `MealPlanTemplate` has `name`, `owner_id`, `created_by`, `cadence`, `span_days` (1 or more), `visibility` and at least one `MealScheduleTemplate` (`name`, `configuration`, `days`, `position`). The days of every schedule must fit the cadence. A template has no dates, attendees or place.

---

## Week start

`WeekStart` is `sunday` or `monday`, and `WeekStart.weekday` is the Python weekday (6 or 0). Every `User` has `week_start`, `monday` by default (ISO 8601); it is a setting for clients and a plan does not store it. `WeekStart` lives in `cynthus.core.user` and is also exported from `cynthus.core.resource`.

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

- `MealPlanCreatedEvent`, `MealPlanUpdatedEvent`, `MealPlanDeletedEvent`. Created, updated and deleted data carry `cadence`, `cycle_count` and `schedule_count` (required on created); none carries `horizon`.
- `MealScheduleCreatedEvent`, `MealScheduleUpdatedEvent`, `MealScheduleDeletedEvent`. Their data carry `schedule_id` and `plan_id`.
- `MealPlanMemberCreatedEvent`, `MealPlanMemberUpdatedEvent`, `MealPlanMemberDeletedEvent`.
- `MealPlanAccessRequestCreatedEvent`, `MealPlanAccessRequestUpdatedEvent`, `MealPlanAccessRequestDeletedEvent`.

---

## The workspace owner claim (D12)

An access token may carry `workspace_owner_id`, the owner of the token's workspace. `TokenIssuer.issue` and `issue_token` take `workspace_owner_id=None` and write it as a string only when it is given. `TokenVerifier` reads it into `TokenClaims.workspace_owner_id` only when it is a JSON string holding a UUID in the canonical hyphenated form; anything else is None, and a token without it still verifies. Auth fills the claim (cynthus-trust, S3).

---

## Test support

`cynthus.core.test.factory` has `MealPlanFactory` (a weekly plan from Monday 7 to Sunday 13 December 2026, owned by the workspace owner), `MealScheduleFactory` (three meals a day, Monday to Friday), `MealScheduleConfigurationFactory` (the standard configurations in turn), `MealPlanTemplateFactory`, `MealScheduleTemplateFactory`, `MealPlanMemberFactory`, `MealPlanAccessRequestFactory`, `MealServiceFactory`, `MealEventFactory`, `MealEventRequestFactory` and a factory for each of the twelve events. `cynthus.core.test.fixture` has a fixture for each, named in snake case (`meal_plan`, `meal_schedule_created_event`).
