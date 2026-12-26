---
title: React post-action refresh silently wipes the completion banner it was meant to follow
task: 869erpty4 (a client Insights)
date: 2026-08-30
---

## Pattern

A component follows the common "run an action, then refresh the list" flow:

```js
const handleAction = async () => {
  try {
    await doThing();
    setSuccess('Done'); // or setError('Failed: N of M')
  } catch (err) {
    setError(...);
  }
  await loadList(); // refresh the underlying data
};

const loadList = async () => {
  setLoading(true);
  setError(null);   // <-- unconditionally clears the banner just set above
  try {
    const res = await api.get(...);
    setData(res.data);
  } finally {
    setLoading(false);
  }
};
```

If `loadList`'s early lines run **synchronously** relative to the `setError(...)`/`setSuccess(...)`
call before it (i.e. no `await` separates them), React batches both updates into the same
commit and the later `setError(null)` wins — the completion banner is set and then wiped in the
same render, so it is never actually painted. This is easy to miss because:

- Success-only banners are unaffected if the refresh function only clears `error`, not `success`
  (a common asymmetry — refresh functions usually exist to recover from a *load* failure, so
  they reset `error`, not `success`). Tests that only exercise the happy path won't catch it.
- If `loading` is also set to `true` synchronously, the whole component can early-return into a
  generic full-page loading skeleton (`if (loading) return <Spinner/>`), which additionally hides
  *all* page content — including the banner — regardless of the state-clearing race above. Two
  independent ways for the same symptom to occur.
- The bug reads as "nothing happened" to a user watching a slow bulk operation, which is easy to
  misdiagnose as "the progress indicator never appeared" rather than "it appeared and was
  instantly overwritten by its own follow-up refresh."

## Fix

1. Give the refresh function a `{ silent: true }` opt-out for callers that don't want the
   full-page loading swap (they already have valid data on screen and just want to re-fetch it).
2. For any state the refresh function clears as a side effect of owning its *own* error path
   (e.g. "failed to refresh" needs `setError` too), the caller must **re-apply** its own banner
   *after* `await`-ing the refresh, not just before it — the refresh's own `setError(null)`/reset
   happens synchronously inside its own call, ahead of any state the caller set moments earlier
   in the same synchronous script region.

```js
const applySummary = () => { if (failed) setError(msg); else setSuccess(msg); };
applySummary();                       // shown immediately
await loadList({ silent: true });     // no full-page swap, doesn't own our banner
applySummary();                       // re-applied in case loadList's own reset ran
```

## Where this showed up

`HierarchicalSyncView.jsx` (a client Insights sync page) — `handleBulkAction`'s completion banner
for a bulk push with failures was being wiped by its own trailing `await loadComparison()` call,
which unconditionally ran `setLoading(true); setError(null);` as its first two lines. The
success-only path was unaffected (masking the bug in existing tests, which only asserted the
success case), so this was invisible until building a test with a deferred promise to inspect
mid-flight banner state.

## Generalization

Any component with an "action → refresh" pattern where the refresh function owns its own
loading/error reset is a candidate for this bug on the *failure* path specifically. Worth a
quick audit wherever a similar `load*()`/`refresh*()` helper is called right after a
`setError`/`setSuccess` from an action handler in the same file.
