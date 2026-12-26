---
title: A board-switch loading gate needs a staleness guard, and CDP network throttling is how you catch the race
source: TaskManager task 3730 (skeleton loading state on board switch), PR #136
type: code-pattern
date_integrated: 2026-09-19
tags: [react, race-condition, playwright, verification, taskmanager]
relevance_to_jengo: applies to any "add a loading flag gated on a changing id" fix — a
  common shape for this kind of UI polish task — and to how to actually verify a fetch-timing
  bug when localhost fetches normally resolve too fast to observe the buggy window at all.
---

## What happened

Task 3730 asked for a skeleton placeholder while `BoardView` re-fetches on a board switch
(it isn't remounted, so the previous board's cards stayed visible until the new fetch
resolved). The fix itself was straightforward: a `loading` state set true in the existing
`[board.id]` effect, cleared once `reload()` settled, gating render of a new `BoardSkeleton`
component.

Verifying it live (real Playwright, not just Vitest) surfaced a race the unit tests didn't
catch: React's dev-only `<StrictMode>` double-invokes mount effects, so under CDP-simulated
network latency a *second, redundant* `reload()` call for the board you just switched
**away from** could still be in flight, resolve late, and unconditionally call
`setLanes`/`setItems` with the old board's data — plus clear the new `loading` flag via the
`.then()`/`.catch()` callbacks, which have no idea a newer request has since superseded them.
Net effect: the skeleton would correctly appear, then flip back to the *old* board's stale
cards under the *new* board's header and get stuck there, because the actually-correct
in-flight fetch for the new board hadn't resolved yet either. This is strictly worse than the
bug being fixed (before, at least the numbers/labels matched what was rendered).

## The fix

A `useRef` holding the latest `board.id`, updated unconditionally on every render (no
`useEffect` needed — assigning to a ref during render for a "latest value" read in an async
callback is a standard, safe pattern). `reload()` and its calling effect both capture the id
they were fetching for at start, and compare against the ref before applying `setLanes`/
`setItems`/`setLoading(false)`; a stale mismatch is a silent no-op.

```ts
const boardIdRef = useRef(board.id)
boardIdRef.current = board.id  // always the latest committed id

const reload = useCallback(async () => {
  const requestedBoardId = board.id
  const [l, i] = await Promise.all([api.swimlanes(board.id), api.items(board.id)])
  if (boardIdRef.current !== requestedBoardId) return i  // superseded — drop it
  setLanes(l); setItems(i)
  return i
}, [board.id])
```

## Why this matters beyond this one task

This is the exact "Effects that fetch data need to handle the async race on
unmount/prop-change" rule already called out in this repo's stack-specific guidance — but
it's easy to read that rule as "only matters for slow real networks" and skip it for a
same-machine `localhost` fetch that "always" resolves before anything else could change. It
doesn't: React StrictMode's dev-only double-invoke is enough to trigger the exact same race
class on every single mount, with zero user action needed. **Any future "gate a loading flag
on a changing id" fix in this codebase (or similarly-shaped ones) needs this same staleness
guard, not just the flag itself** — reviewers should treat "did they guard against a
superseded fetch resolving late" as a required checklist item alongside "does it clear on
every id change," not an edge case.

## How the race was actually found: CDP network throttling made an invisible bug visible

A plain `dotnet run` + `npm run dev` + Playwright click-and-check pass would **not** have
caught this — on unthrottled localhost, every fetch resolves in single-digit milliseconds,
so the buggy window is too narrow to ever observe, StrictMode-duplicate or not. The fix was
opening a raw CDP session and calling `Network.emulateNetworkConditions` with an artificial
latency (700ms was enough) before navigating:

```python
client = await context.new_cdp_session(page)
await client.send("Network.enable")
await client.send("Network.emulateNetworkConditions", {
    "offline": False, "latency": 700, "downloadThroughput": 50000, "uploadThroughput": 50000,
})
```

Then sampling DOM state at several short delays (0/30/80/150ms) after the triggering click,
rather than a single `wait_for_selector` at the end — the single-snapshot version is exactly
what would have missed this, since the skeleton looked correct on the very first frame and
only flipped to the wrong content 60-150ms later. **Any verification of a loading-state /
race-condition fix on this stack should default to CDP-throttled multi-sample polling, not a
single before/after snapshot**, whenever the thing being verified is specifically about
*timing* rather than end-state correctness.
