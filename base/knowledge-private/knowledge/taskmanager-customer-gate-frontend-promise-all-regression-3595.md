---
title: Adding a backend role-gate to an existing endpoint can silently break a Promise.all-combined frontend call for that role
source: JengoWork task 3595 (TaskManager), PR #118
type: pattern
date_integrated: 2026-09-17
tags: [taskmanager, authorization, frontend-regression, multi-tenant, promise-all, security-hardening]
relevance_to_jengo: Jengo repeatedly ships security-hardening PRs that add a 403 to a previously ungated endpoint (tenant/customer isolation work is a recurring theme on the TaskManager board — task 460, 3580, now 3595). This is the first time that specific class of change was caught introducing a live frontend regression before merge, rather than surfacing later as a "testing failed" bounce.
---

# Adding a backend role-gate to an existing endpoint can silently break a Promise.all-combined frontend call for that role

## Core Claims
1. A security-hardening PR that adds `if (IsCustomer) return Forbid();` to an endpoint that was previously reachable by every authenticated role changes that endpoint's failure mode for that one role from "200 OK" to "403 Forbidden, `req()` throws."
2. If any frontend code path fetches that endpoint alongside others via `Promise.all([...])` and awaits the combined result before setting state, the newly-forbidden call rejects the WHOLE combination — not just its own slice of state.
3. This is invisible to a diff-only code review of the backend controller: the controller change is textually correct and matches the established pattern (e.g. `IsCustomer` already gates other fields the same way). The regression only exists in the frontend call site, which the task's own Done-when list never mentioned because the task was scoped as backend-only.
4. `dotnet test`/backend test suites cannot catch this at all — the regression is entirely in `frontend/src/App.tsx`, a different project, with no shared test coverage connecting the two.

## Key Concepts
- **Promise.all fail-fast semantics**: `Promise.all` rejects as soon as ANY of its member promises rejects, discarding the results of promises that already resolved. A `loadTree()`-style loader that combines an always-succeeds call (`api.boards()`) with a now-sometimes-403s call (`api.folders()`) loses the boards result too, even though boards loaded fine.
- **Silent failure via outer .catch()**: in this codebase (`App.tsx`), the combined load sits inside `.then(...).catch(e => { if (!(e instanceof UnauthorizedError)) console.error(e) })` — a 403 gets logged to console and nothing else. No user-visible error, no ClickUp-detectable symptom besides "customer's board list is empty," which looks exactly like a data problem, not an auth-gate side effect.

## Key Relations
- Backend authorization tightening (adding a role gate) → changes an endpoint's status code for one role → breaks any frontend aggregation (`Promise.all`, `Promise.allSettled` misused as `.all`, a shared loading hook) that assumed every member call always succeeds for every role.
- The established codebase pattern for tolerating a per-role optional dependency already existed one call away in the SAME file (`api.approvals().then(...).catch(() => {})`), making the fix a one-line, convention-consistent change (`api.folders().catch(() => [])`) rather than new plumbing.

## Architecture / Mechanism
In `TaskManager.Api/Controllers/FoldersController.cs`, every endpoint got `if (IsCustomer) return Forbid();` (task 3595 — customers should never see or manage the internal folder tree, mirroring the existing `FolderId`/`AgiMonitored` internal-only fields on boards).

`frontend/src/App.tsx`'s `loadTree()`:
```ts
const [boardList, folderList] = await Promise.all([api.boards(), api.folders()])
setBoards(boardList)
setFolders(folderList)
```
Before the gate: `api.folders()` always resolved (200, possibly empty array) for every role. After the gate: for a customer, `api.folders()` rejects (403 → `req()` throws `Error`). `Promise.all` rejects. `setBoards`/`setFolders` never run. The customer's entire board list — the exact self-serve feature the immediately-preceding task (3580) had just shipped — silently stops rendering, with only a swallowed `console.error` as a trace.

Fix: `api.folders().catch(() => [])` — folders were never shown differently for customers anyway (a customer's boards always have `FolderId == null` server-side, so the folder tree UI has nothing to render for them regardless), so falling back to an empty list on failure changes nothing observable for a healthy call and prevents the failure from poisoning the boards load.

## Implications for Jengo
- **When a task's Done-when list is scoped to "backend only" but the change adds a NEW 403 to an endpoint that previously always succeeded for the affected role, grep the frontend for every call site of that endpoint before considering the task done** — specifically for `Promise.all`/`Promise.allSettled().then(r => r.map(x => x.value))`-style aggregation, a shared data-loading hook, or anything that fires the call unconditionally on app boot rather than only when the gated UI feature is actually used.
- This generalizes beyond TaskManager: any time a fix closes an authorization gap by making an existing endpoint role-conditional, the fix is not "done" at the backend test suite passing — it needs a frontend-regression sweep for that specific role's other in-flight features.
- Cheap detection heuristic used here: `grep -rn "api\.<endpointMethod>(" frontend/src` to find every call site, then read each one's surrounding `Promise.all`/error-handling shape rather than assuming the endpoint is only ever called in isolation.

## Connections to Existing Knowledge
- Sibling of the broader TaskManager multi-tenant/customer-role-gating thread: `taskmanager-boardaccess-helper-doc-comment-overstates-coverage-3580.md` (found the gaps this task closed), and the TaskManager index memory entries for board 3 tenant work (task 460 origin).
- Same underlying lesson as `a client-i18n-followup-chain-shared-block-at-scope-boundary-869ek3x2t.md` — a task's own Done-when scope boundary is not a safe proxy for "everything this change touches," and a live/functional check outside the stated scope is what actually catches the gap.

## Actionable Takeaways
- Before finalizing ANY PR that adds a new authorization gate (a `[Authorize]` role check, a `403`/`Forbid()`) to a previously-open endpoint, grep the frontend (or any other consumer) for existing call sites and specifically check for `Promise.all`/combined-await patterns that assume the call always succeeds.
- Prefer the existing codebase convention for "this call is optional/best-effort" (a `.catch(() => <safe-default>)`) over inventing a new error-handling shape, when one already exists nearby in the same file.
