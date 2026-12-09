# Releases

Services install this library from a release tag, never from a branch.

```text
git+https://github.com/TechClusiveSolutions/cynthus-shared@v0.1.0
```

A tag names exactly the code a service was built and tested with. Because the pin lives in the service's `requirements.txt`, Docker rebuilds the pip layer exactly when the pin changes, so a new release always reaches the image.

- `dev`: Merged work. CI in the service repositories tests against it.
- `main`: Promoted from `dev` with a merge commit (never squashed, so the branches do not diverge).
- `vX.Y.Z`: A release: a tag on `main`.

## Cutting a release

1. Open a pull request from `dev` into `main`, wait for CI, and merge it with a **merge commit**. Do not delete `dev`.
2. Tag the new `main` commit with the next version: `git tag vX.Y.Z origin/main && git push origin vX.Y.Z`. While the library is young, a new signal or class is a minor version (`v0.2.0`) and a fix is a patch (`v0.1.1`).
3. In each service repository, change the pin in every `requirements.txt` that names `cynthus-shared` to the new tag, and open a pull request. A service that needs the new release cannot merge before it is tagged.
4. Rebuild the images that changed (`docker compose build <service>`); no `--no-cache` is needed once the pin has changed.

Never move or delete a published tag. A bad release is replaced by a new patch version.

## Releases so far

- `v0.1.0`: The JWT classes in `cynthus.security`, the identity audit signals, the inventory request and response signals, and the shared signal publisher that keeps one sender open.
- `v0.11.0`: A RabbitMQ signal broker (`RabbitMqSignalPublisher`, `RabbitMqSignalSubscriber`) beside Service Bus, chosen by `SIGNAL_BROKER`, and the `SignalBroker` factory that `ServiceApplication` uses. Every release is listed in `CHANGELOG.md`.
- `v0.11.1`: A RabbitMQ broker that is reconnecting is reported as `SignalBusUnavailable`, so a request gets the 503 answer instead of a 500.
- `v0.12.0`: `ServiceApplication` can host several domain services in one process (`ServiceModule`, `modules=[...]`) over one broker connection, with per-module signal health, and a handler time limit (`SIGNAL_HANDLER_TIMEOUT_SECONDS`, default 60).
- `v0.13.0`: The core model classes in `cynthus.core` (users, tenants with parents and billing accounts, workspaces, service identities, resources, events), pure data in one layout, with defaults, shelf fill orders, soft deletes, external accounts, and test factories and fixtures for every class. The tests moved to `test/unit/cynthus`.
- `v0.14.0`: `tenant_id` beside `organization_id` in every signal and access token (ADR-010: the same value under both names, either accepted, old signals still read); `ServiceModule` takes the `Service` identity (ADR-009); `Engagement`, `Place` and `Attendee` in the core model.
- `v0.15.0`: The decision model of ADR-013: `answer_reason`, conditions with an exact-match test against a reply, append-only decisions, `in_reply_to`, and expiry recorded as a decision.
- `v0.16.0`: A token with the nil workspace id is refused: `RequirePermission` answers `409` with the code `workspace_required`, and `SignalAccess` refuses it too. `TokenClaims.has_workspace`, `NO_WORKSPACE`, and an optional `code` on `AccessDenied`.
- `v0.17.0`: The `auth` signal domain and the signals `public.auth.workspace_role.created` and `updated`, with their messages and payloads: Auth publishes them when access to a workspace is asked for and answered (ADR-013).
- `v0.18.0`: An `owner` claim in the access token (`TokenIssuer.issue(owner=...)`, `TokenClaims.owner`): true only for the owner of the token's tenant, read strictly by the verifier (ADR-010).
- `v0.19.0`: `Database.engine(target)` and `Database.get_session(env, service)`, with `DatabaseTarget` reading `DB_*` (production), `TEST_DB_*` (testing) or `DEV_DB_*` (development), and `cynthus.model.Base`, the declarative base with a UUID `id` (issue 173).
- `v0.20.0`: Partner service list signals, events and generator; signal events, hooks, reader and router; the ADR-013 `DecisionPolicy` and the decision signals; and the meal plan request, response, access and tick signals of ADR-015 (issue 162). See `CHANGELOG.md`.
- `v0.21.0`: The meal plan model of ADR-015 (issue 163): `MealPlan`, templates, members and access requests, durations, frequencies, plan roles and the access rule, `WeekStart` and `User.week_start`, the meal events, `MealService`, and the `workspace_owner_id` token claim. See `CHANGELOG.md`.
- `v0.22.0`: Meal plan cadence and schedules (issues 201 and 202): `MealSchedule` and its model, the `public.meal.schedule.*` signals, plan payload schema 3 and `CoreMealSignalSubscription`. Breaking against 0.21.0. See `CHANGELOG.md`.
