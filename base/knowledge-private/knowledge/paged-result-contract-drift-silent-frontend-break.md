---
title: PagedResult Contract Drift — Silent Frontend Break Pattern
source: SEO God task 869deea40 (faq generation error)
type: pattern
date_integrated: 2026-05-25
tags: [api-contracts, pagination, frontend-backend-drift, error-swallowing, seo-god, refinement]
relevance_to_jengo: Refinement-time diagnostic — bug tickets that say "Failed to load X" on a recently-changed list endpoint are almost always contract-drift, not logic bugs. Read both ends before drafting the spec.
---

# PagedResult Contract Drift — Silent Frontend Break Pattern

## The pattern

A backend list endpoint is "improved" from returning `T[]` to returning `PagedResult<T>` (an envelope with `Items`/`CurrentPage`/`PageSize`/`TotalCount`/`TotalPages`). The frontend caller is not updated and still does:

```ts
const response = await axios.get('/api/.../urls')
const allUrls: UrlItem[] = response.data || []
const filtered = allUrls.filter(...)   // TypeError: allUrls.filter is not a function
```

The error is caught by a generic `catch` block that sets a user-facing message: `err.response?.data?.message || 'Failed to load pages'`. The real `TypeError` is logged to console but never surfaced — the user sees only the fallback string, and the bug looks like a backend/auth/data problem.

## Why it stays hidden

1. **TypeScript doesn't catch it.** `axios.get<T>()` is rarely typed, so `response.data` is `any`. Assigning `any` to `UrlItem[]` is silently accepted.
2. **Backend tests still pass.** Both shapes return HTTP 200; the contract test is only on status, not body shape.
3. **The error handler hides the diagnosis.** A `console.error` is not a server log; in production, no one sees the TypeError.
4. **The fallback message is plausible.** "Failed to load pages" reads like a network/auth issue, sending engineers to the wrong layer.

## Real instance (2026-05-25)

- Ticket: SEO God 869deea40 "faq generation error" — UI shows "Failed to load pages".
- Cause: `UrlsController.GetUrls` at `seo-god/backend/SEOGod.API/Controllers/UrlsController.cs:66-103` returns `PagedResult<UnifiedUrlDto>` (envelope) after a pagination retrofit.
- Caller: `FaqGenerationPage.loadTopPages` at `seo-god/frontend/src/pages/FaqGenerationPage.tsx:82-122` reads `response.data` as `UrlItem[]`, calls `.filter()`, throws, catches, banner.
- Fix path chosen during refinement: don't just teach the FE to read `.Items` — add a server-side `GET .../urls/top?limit=10` that does the ranking the FE was doing client-side, return a flat `UnifiedUrlDto[]`. Cleaner contract, simpler FE, and the ranking formula lives once.

## Detection heuristic — bake into refinement

When a refinement ticket fits all three:

1. Title pattern `<feature> error` / "Failed to load X" / "broken"
2. Frontend page calls a recently-changed list endpoint
3. Backend controller uses `PagedResult<>` or `IPagedList<>` or similar envelope

→ Phase 2 codebase analysis MUST read both ends (FE caller + BE return type) before drafting. Don't trust the user-facing error string as a cause — it's the fallback after the real exception was swallowed.

## Counter-pattern — three durable fixes

1. **Type the axios call.** `axios.get<PagedResult<UrlItem>>(...)` makes the contract explicit and the compiler catches the next drift.
2. **Log the underlying error.** In the FE catch, surface `err.message` (TypeError text) in addition to the user-friendly fallback — at minimum to console with a distinct prefix, ideally to a Sentry-style sink.
3. **Prefer purpose-built endpoints over generic list + client-side ranking.** "Top N by importance" is a server concern; pushing it to the client means every client re-implements the ranking and breaks when the shape changes.

## Cross-connections

- Links to [[ai-suggester-applier-allowlist]] — same shape: FE assumes the backend lets it write a field, backend silently doesn't, no error path surfaces the divergence. Three-layer fix in both cases.
- Links to [[refinement-verify-ticket-counts]] (clickup-refinement pitfall #6) — verify both ends of any claim, including "the feature is broken because X".

## Update 2026-08-26 — recurrence #3 + the fix pattern is now spreading unevenly across callers

Task 773 (AIBlogsPage.loadIdeas): identical shape, same `GET /api/blog/website/{id}` endpoint (`BlogController.GetWebsitePosts`, `backend/SEOGod.API/Controllers/BlogController.cs:61`) returning `PagedResult<BlogPost>`. `AIBlogsPage.tsx` still had `Array.isArray(response.data) ? response.data : []` — i.e. it defaulted to an EMPTY array on the envelope shape rather than throwing, so ideas silently vanished on every reload with no console error at all (worse than the original 869deea40 instance, which at least threw a catchable TypeError). Fixed by unwrapping `response.data?.items ?? []` (PR #710).

While reviewing, grepped every other frontend caller of this SAME endpoint (`grep -rn "api/blog/website/\"" frontend/src`) and found the fix has been applied inconsistently across sibling call sites over time, presumably as each page's own bug got reported independently rather than as one sweep:
- `BlogPage.tsx`, `AIFindabilityPage.tsx`, `SprintPlannerPage.tsx` — already correctly unwrap `.items`
- `AIBlogsPage.tsx` — fixed this session (task 773 / PR #710)
- `ContentCalendar.tsx`'s error-fallback path (`loadPosts`'s `catch` block) — STILL does `setPosts(response.data)` with zero unwrap, live and unfixed. Filed as follow-up task 785 rather than blocking PR #710 (different component, fallback-only path, out of task 773's own scope).

**Generalized takeaway:** this bug class in seo-god is not confined to one page — it recurs per-caller because each fix targets only the reported symptom. Whenever a `PagedResult`-unwrap fix lands on ANY page, a repo-wide grep for other callers of the SAME endpoint (not just the same bug shape elsewhere) is cheap and has now caught a live, unfixed sibling twice (see also the SIBLING-SAVE-PATH-SHARES-UNFIXED-BUG review-protocol check, which generalizes this beyond seo-god). Worth a dedicated audit ticket sweeping every frontend caller of every `PagedResult`-returning endpoint in one pass rather than continuing to fix these one QA report at a time.

## Update 2026-08-26 (later) — recurrence #4 closed: the error-fallback residue (task 785, PR #727)

The `ContentCalendar.tsx` sibling flagged above is fixed: `loadPosts`'s catch-block fallback now does `Array.isArray(data) ? data : (data?.items ?? [])` and requests `?pageSize=100` (the `PagedResult.ClampPageSize` max), mirroring PR #710. Regression test `ContentCalendar.fallback.test.tsx` mocks the `/calendar` call to reject and the plain endpoint to return an envelope; on unpatched code it fails with `TypeError: posts.filter is not a function`.

**Sub-pattern worth naming — the fallback branch is where this class hides last.** The primary code path of `ContentCalendar.loadPosts` was already envelope-aware (it even handles both array and grouped shapes); only the `catch`-block fallback still assigned `response.data` raw. A grep that looks for the *bug shape* (`Array.isArray(response.data)`) does not find it, and a grep for the *endpoint* finds a file that looks fixed at first read because the primary call is correct. What finds it: grep for raw `set<State>(response.data)` / `= response.data` assignments *inside catch/fallback blocks* of any consumer of a `PagedResult` endpoint, and read the fallback path as its own consumer, not as part of the primary one. Fallback branches are exercised only when the primary fails, so they escape both manual QA and the happy-path tests that guard the primary — the same "silent-data-loss shape" persists there long after the visible bug is fixed. The repo-wide audit ticket suggested above is still not filed.

