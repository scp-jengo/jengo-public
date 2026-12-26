---
title: A "skip the next autosave" boolean flag is defeated by React 18's batched re-render — population effects need a value-baseline compare, not an event-ordering flag
source: JengoWork task 1134 implementation (board 3, taskmanager), 2026-09-01
type: pattern
date_integrated: 2026-09-01
tags: [taskmanager, react, autosave, useeffect, batching, frontend, bug]
relevance_to_jengo: general React pattern — any component that (a) populates editable
  local state from a prop/fetch on mount/id-change AND (b) has a separate debounced-
  autosave effect watching that same state is at risk of this exact bug, not just
  TaskEditor.tsx
---

# A one-shot "skip autosave" ref flag doesn't survive React 18's batched population re-render

## Core claim

`TaskEditor.tsx`'s task-1141 autosave effect used the standard-looking guard:

```ts
const skipAutosaveRef = useRef(false)

// population effect, keyed on [activeId]
useEffect(() => {
  skipAutosaveRef.current = true
  setTitle(target.title); setDescription(target.description); /* ...7 more setState */
}, [activeId])

// autosave effect, keyed on the 9 editable fields
useEffect(() => {
  if (skipAutosaveRef.current) { skipAutosaveRef.current = false; return }
  /* schedule a debounced PUT */
}, [title, description, /* ... */])
```

This looks correct — set the flag right before repopulating, consume it in the very next
autosave run — but it silently fires a real, no-op `PUT` ~1.5s after simply **opening**
any task, with zero user interaction. Confirmed via a Playwright network listener: a
fresh page load, click into a task, do nothing for 5s → one `PUT /api/items/{id}` fires
anyway, with the *unchanged* field values as the payload.

## Root cause

React 18's automatic batching collapses the population effect's several `setState` calls
into a **single** re-render — but that one re-render still causes the autosave effect to
run **twice** around a task switch, because effects execute in declaration order within
each commit:

1. **Render N (mount / activeId change, stale default field values: `title=''` etc.)**
   Both effects run in this commit. Population effect runs first (declared earlier in
   the file): sets `skipAutosaveRef.current = true`, then calls the batch of `setState`.
   Autosave effect runs next in the *same* commit, since it's mandatory on every effect's
   first invocation: sees the flag `true`, consumes it (`= false`), returns early. So far,
   correct — no PUT scheduled from this run.
2. **Render N+1 (the population's batched setState lands — real values now in state)**
   Only the autosave effect's dependencies changed between N and N+1 (population effect's
   own dep, `activeId`, didn't change), so only the autosave effect re-runs. It checks the
   flag: **already `false`**, consumed one render too early in step 1. It proceeds,
   schedules the debounce, and 1.5s later PUTs the task's own current (=unchanged) values
   back to the server.

The flag protects the *first* autosave-effect invocation after a task switch, but the
invocation that actually matters — the one seeing the real, changed field values — is the
*second* one, and by then the flag is already spent. This is invisible from reading the
code top-to-bottom; it only shows up by reasoning about React's per-commit effect
ordering, or by empirically watching network traffic.

## Why this matters beyond a wasted PUT

Task 1134 added "Last modified by Y on date" driven by this same PUT path
(`ActivityLogger`/`WorkItemsController.Update` bump `UpdatedByUserId`/`UpdatedUtc`
unconditionally whenever the endpoint is called, even when `editSummary` is empty — see
[[jengo-registry-machine/pr-dependencies.md]] for the PR #38 merge notes). So this bug
wasn't just wasted network traffic — it made "last modified" **lie**: any task a
teammate merely opened to look at would silently show as freshly modified *by them*,
with no real edit behind it. A feature whose whole point is trustworthy attribution was
undermined by an unrelated sibling feature's effect-ordering bug.

## The fix: compare against a value baseline, not a one-shot flag

Replace the boolean with a ref holding the last-known-persisted field values (set
alongside the population effect's `setState` calls, and refreshed after every successful
save). The autosave effect skips whenever current state matches the baseline exactly —
this is immune to the render-count race because it's a **value equality check**, not an
assumption about which render "consumes" a flag:

```ts
const baselineRef = useRef<{title: string; description: string; /* ... */} | null>(null)

// population effect
useEffect(() => {
  const snapshot = { title: target.title, description: target.description, /* ... */ }
  baselineRef.current = snapshot
  setTitle(snapshot.title) /* ...etc, from the same snapshot */
}, [activeId])

// autosave effect
useEffect(() => {
  const baseline = baselineRef.current
  if (baseline && /* every tracked field === baseline's */) return  // not a real edit
  /* schedule debounced PUT, then on success: baselineRef.current = { the saved values } */
}, [title, description, /* ... */])
```

Both the render-N and render-N+1 invocations now correctly no-op (baseline matches state
in both), and a genuine later edit correctly diverges from the baseline and schedules a
save. As a side benefit, this also prevents a *second* redundant autosave from firing
immediately after a real save completes (state now matches the freshly-updated baseline).

## Generalizable pattern

Any component with this shape is at risk:
- An effect that populates several pieces of local editable state from a prop/fetch,
  keyed on an id (a "load this record into the form" effect).
- A *separate* effect, keyed on that local state, that debounces/autosaves changes back
  to the server.
- A boolean "just populated, don't autosave" ref flag bridging the two.

The boolean-flag pattern only works if the population effect's state-setting is
guaranteed to resolve in the exact same commit the autosave effect checks the flag in —
which is not guaranteed once population sets more than one piece of state (React then
needs an extra render to apply them, and the autosave effect necessarily re-fires for
*that* render too). Prefer a value-baseline comparison for this class of guard.

## Connections to existing knowledge

- [[taskmanager-taskeditor-autosave-gap-1141]] — the refinement doc that scoped the
  original autosave feature; its own verification pass edited a field immediately after
  opening the task, so the "does merely opening a task also fire a save" case was never
  isolated and this bug shipped unnoticed through that task's own review.
- [[taskmanager-develop-is-trunk-not-main-despite-task-technical-notes-1008]] — same repo,
  general branch convention this PR also had to follow when merging develop back in.

## Outcome (this session)

Fixed in the same PR (#38) that shipped task 1134's creator/last-modified feature, since
the bug directly falsified that feature's own output. Verified via a Playwright network
listener: idle-viewing a task for 3-5s with zero interaction fires zero `PUT`/`POST`
requests; a real field edit still fires exactly one, 1.5s after the edit stops.
