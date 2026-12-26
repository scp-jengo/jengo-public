---
name: seo-god-orphan-page-checker-duplicate-task-3176-vs-1424
description: Task 3176 (SEO God orphan/under-linked page detector) was a byte-similar duplicate of already-shipped task 1424; also documents a second, previously-unseen score-gate stage on JengoWork (review_confidence required to enter `testing`, separate from the backlog-exit scores gate)
metadata:
  type: project
---

## Duplicate ticket, already shipped

Task 3176 ("[Super-Scan] Orphan/under-linked key-page detector - flag sitemap pages with zero
homepage/nav inlinks") asked for exactly what task 1424 ("SEO God feature: Orphaned High-Value
Page Detector") already shipped: `OrphanPageChecker.cs`
(`backend/SEOGod.Services/Audit/Checkers/OrphanPageChecker.cs`) — crawls the sitemap, diffs it
against the homepage+nav inlink graph (bounded supplemental crawl), flags zero/near-zero-inlink
sitemap pages, ranks by GSC impressions/word count/depth. DI-registered
(`Program.cs:490-491`), has its own test suite (`OrphanPageCheckerTests.cs`), merged to
`develop` (commit `e93ee845`, 2026-09-03). `C:\buildagents\seo-god\build-status.json` confirmed
deploy commit `5fa37419` (which includes it) live with `smokeCheck: pass` and
`"2389 passed, 0 failed, 0 skipped"` on the SAME DAY 3176 was dispatched.

Both tickets' descriptions independently cite the exact same evidence phrase ("companion list1
task filed this run") and the same a client project.com `/art-revisionist-vs-atteste/` instance —
this wasn't a coincidental overlap, it's the same finding re-filed. 3176's own new instance
(example.com `/jengo-portfolio/`) is additional evidence for the same already-shipped
checker, not new scope.

**Lesson: before drafting a spec for a "detect X and surface it as an audit finding" SEO God
ticket, grep `backend/SEOGod.Services/Audit/Checkers/` for a checker whose docblock already
names the same mechanism** — this repo has 17+ checkers and the newest ones' docblocks
routinely cite their own originating task ID and the client-site instances that motivated them,
which is often a faster duplicate-detection signal than a same-list ClickUp sibling scan (pitfall
#10 in `skills/clickup-refinement.md`), especially when the duplicate ticket was filed weeks
after the original and has drifted past the "same day, adjacent orderindex" heuristic that scan
optimizes for.

## Two-stage score gate: backlog-exit vs. testing-entry are DIFFERENT gates

`skills/clickup-refinement.md`'s SCORE-GATE 422 HANDLING section (and the orchestration prompt's
own copy) documents the gate that blocks leaving `backlog`/`needs input`
(`{"gate":"scores","missing":["value","effort"]}` — `intent_confidence` had already been set).
Repairing that and retrying produced a SECOND, different 422 on the exact same status PUT (to
`testing`): `{"gate":"review_confidence","missing":["review_confidence"],"reason":"review_confidence
must be set before a task can enter a testing lane"}`. This is a second, independent gate keyed
to the TARGET status (`testing`), not the source status — not previously documented anywhere in
the knowledge base. `review_confidence` was null server-side, so setting it was safe under the
IDEMPOTENCY rule (only set a field the 422 itself names AND that is currently null).

**Practical implication:** when reconciling a duplicate/already-shipped backlog ticket straight to
`testing` (per the JENGOWORK STATUS GATE note's "use testing for a duplicate whose underlying
work is verified live/merged elsewhere"), budget for up to two sequential repair-and-retry
cycles, not one — the backlog-exit scores gate and the testing-entry `review_confidence` gate
fire independently and sequentially, each only visible once the prior one is satisfied. Still
apply the "one repair attempt per 422, never retry-loop" rule per-gate; two distinct gates firing
in sequence is not the same as retry-looping the same gate.

See also `jengowork-put-description-value-effort-auto-advances-backlog-to-refined-392.md` (the
sibling gate for the backlog->refined transition) and
`jengowork-testing-status-server-blocked-review-is-ceiling.md` (general JengoWork status-gate
context, now superseded on the human-lane-kind point per this session's own dispatch prompt,
2026-08-18).
