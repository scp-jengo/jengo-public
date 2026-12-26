---
name: lango-jengo-workspace-pep-implementation-3294
description: How task 3294 actually shipped the jengo-workspace Lango Target + PEP - a DatabaseSeeder pattern for a new external Target/key with no self-service endpoint, the EndpointPattern-must-equal-Action gotcha in RemoteDecisionRequest, the "Lango" scheduled-task deploy mechanics on the dev server, and a throwaway-instance verification recipe that never touches the live multi-user portal
metadata:
  type: project
---

Implementation follow-up to [[lango-remote-decide-endpoint-no-observe-override-3294]] (which
covered the refinement-time finding: raw `/decide` carries no `NotEnforced` override). This doc
covers what happened building the actual PR pair (<github-org>/lango#15,
<github-org>/jengo-cloud-workspace#52).

**Seeding a brand-new external Target + PEP key with no self-service endpoint**: the pattern is a
small standalone catalogue class (`JengoWorkspaceCatalogue.cs`, mirroring `ControlPlaneCatalogue`'s
shape: `Target`/`Endpoints` as static properties, deterministic ids) plus two `DatabaseSeeder`
additions - one method that seeds the Target+Endpoints *unconditionally on every start* (so a later
release can add another endpoint without a migration, exactly like `SeedControlPlaneTargetAsync`),
and one that seeds the Principal+ApiKeyEntity *through the `ApplyOnceAsync` journal* so it happens
exactly once ever. The raw API key only exists in memory for the one seed run that creates it -
generate it with `RandomNumberGenerator.GetBytes(32)`, store only `CallerResolver.HashKey(raw)`,
and `_logger.LogWarning` the raw value once (the journal guard is what makes "once" true across
every future restart, not a separate flag). A reused `Target` row must never have its
`EnforcementMode` re-asserted on every start once seeded - test for that explicitly (an operator
who moved a target from Observe to Broker would otherwise get silently reset back to Observe on the
next deploy).

**The EndpointPattern gotcha, confirmed the hard way**: sending only `action` in the
`RemoteDecisionRequest` (matching the Done-when's literal wording, "target id, an action name, and
the ... principal") produces a working decision, but `DecisionRequestBuilder.ResolveEndpointAsync`
never finds the endpoint you seeded, because endpoint resolution is a *separate* lookup keyed on
`EndpointId`/`EndpointPattern`, not derived from `Action`. The audit record's own `Explanation` says
so plainly ("The endpoint was not in the catalogue, so the target's Elevated sensitivity floor
applied") - which is how this was caught, by reading a real live audit row rather than trusting a
green build. The existing in-process convention (`ControlPlaneGuard.AuthoriseAsync`) resolves its
endpoint by matching `operation` (its one string) against `Pattern`, i.e. action and endpoint
pattern are the same string by convention everywhere else in this codebase - so a new PEP should
send `endpointPattern: action` too, not just `action`, whenever it seeded a 1:1 action-to-endpoint
catalogue (which is the common case for a small, single-action PEP like this one).

**Scheduled-task deploy mechanics** (dev server): the API runs as a Windows Scheduled Task (not NSSM,
not IIS), started by a small cmd wrapper, with output redirected to a log file. It uses SQLite in WAL
mode, so a separate process can read the database safely with Python's stdlib `sqlite3` opened
read-only (`file:...?mode=ro`) while the app is live. Redeploy recipe: stop the scheduled task →
`dotnet publish -c Release` → copy the output while excluding the environment-specific appsettings
files (preserves the environment config and the data/logs directories) → start the task → poll
`/health/ready` until it answers `ready` again (a few seconds). Low-risk to do mid-session on this
instance: per ADR 0023 this is an explicit development posture with no real traffic yet, unlike the
co-located portal that has real users.

**Verification without touching the live multi-user portal**: reused the convention from
[[jengo-cloud-workspace-foundation-pr-manual-deploy]] ("use a throwaway local instance ... rather
than touching the live multi-user deployment") for something more specific than a UI check - proving
a real network call landed in a real remote system's audit trail. Recipe: start a scratch fake HTTP
backend on a throwaway port that answers `POST /api/sessions` with a 201 body shaped like the real
one; write a one-line Node script that HMAC-signs a session cookie with a throwaway `SESSION_SECRET`
using the exact algorithm `router.js` itself uses (no OIDC/IAM dance needed - the secret is fully
under the test's own control); point a scratch `router.js` process (its own port, its own
`JENGO_MAP_FILE`, its own `JENGO_AUDIT_DIR`, so it never touches `C:\jengo-portal`) at the real
deployed Lango.Api; `curl -X POST` the scratch router with the signed cookie; then read the *real*
target system's own audit/log evidence (here, a live `SELECT` against `audit_records`) rather than
trusting the caller's own success log line. This proved both the happy path (a real audit row with
the right `EndpointId`) and the fail-open path (stop Lango.Api entirely, confirm the scratch router
still answers 201 in tens of milliseconds) without any risk to real users' live
sessions.

## Key relation

Extends [[lango-remote-decide-endpoint-no-observe-override-3294]] (the refinement-time finding this
task shipped a fix for) and [[jengo-cloud-workspace-foundation-pr-manual-deploy]] (the
throwaway-instance verification convention this reused). Sibling of
[[lango-board64-workspace-tasks-cross-repo-premise-3297]] (the same cross-repo task family).
