---
title: A PR's own body can concede the task's core requirement is still unmet — don't let a narrow, real bug fix launder that into an implicit pass
source: task 869ebn58p (a client Insights, "Unify the public website into one React application")
type: pattern
date_integrated: 2026-07-31
tags: [clickup-review, scope-mismatch, qa-false-vs-real-bounce, a client-platform, soft-nav]
relevance_to_jengo: sharpens the existing scope-mismatch/QA-verification checks with a case where the implementer's OWN PR description is the confession, not a hidden gap a reviewer has to dig for
---

# A PR's own body can concede the task's core requirement is still unmet

## Core Claims

1. When a task's description prescribes a specific SOLUTION architecture (not just an
   observable outcome), an implementer can satisfy the literal "Done when" bullets via a
   materially cheaper, different architecture, and then have a human QA reviewer correctly
   reject it for not matching the prescribed solution — this is not automatically a false
   bounce, even if the cheaper implementation's Playwright evidence is real and accurate.
2. The clearest signal that a QA rejection is REAL (not a false-bounce pattern) is when the
   very next PR opened to address the rejection explicitly states, in its own body, that the
   core complaint remains out of scope. That is a first-party concession, stronger evidence
   than any reviewer-side static analysis.
3. A real, narrow, well-verified bug fix (worth merging on its own merits) and an unresolved
   core-requirement gap (worth bouncing the task for) are not mutually exclusive verdicts —
   both can and should be acted on in the same review pass.

## Key Concepts

- **Solution-prescribed task vs outcome-prescribed task**: some ClickUp tasks name a specific
  technical approach ("extend the React app to own all routes with client-side routing; PHP
  becomes thin mount points"), not just a testable outcome ("no full-page reloads"). A diff
  can pass every outcome-level "Done when" bullet while still not doing what the task asked,
  if the task's Solution section is read as binding (which it is here, reinforced by an
  explicit "team decision" citation in the Problem section, not merely a suggestion).
- **First-party concession**: PR #767's own description read "The underlying architecture ...
  is the deliberate tradeoff PR #751 already made ... This PR only fixes the concrete
  navigation-breaking bug; it doesn't revisit that architecture decision." That sentence,
  written by the implementer/prior session itself, is stronger evidence of an unresolved gap
  than any grep or diff a reviewer could run.

## Architecture / Mechanism

Timeline on this task:
1. PR #751 merged: generalized an existing homepage-only "soft-nav" (click-intercept + fetch
   + DOM-swap + pushState) to cover the whole public site, instead of building a literal
   client-owned React Router covering all 17 templates. Every URL still full-page-renders via
   PHP; only in-app navigation avoids the full reload. Multiple agent sessions independently
   verified this Playwright-clean (zero full reloads, back/forward works, deep links resolve,
   title/canonical updates) — all TRUE, and satisfying the literal "Done when" bullets.
2. Human QA (a team member) retested and bounced the task back to `todo`: "the site remains hybrid" —
   citing PHP full templates (`page-about.php`, `page-search.php`, `page-propose.php`) still
   existing and several `.tsx` components using plain `<a href>` rather than one client-routed
   app owning every route.
3. A follow-up PR (#767) was opened investigating the QA bounce. It found and fixed a REAL,
   separate bug (fullscreen nav overlay + header search bar living outside the swapped
   content region, so they never closed on soft-nav — which reads exactly like "navigation is
   broken" to someone clicking through the menu). Verified live via FTP deploy + fresh
   Playwright chain.
4. But PR #767's own body explicitly stated the underlying architecture question (PHP pages +
   soft-nav vs. a literal React-Router SPA) was NOT revisited — "deliberate tradeoff ... not
   changed here."

## Implications for Jengo

- Merge the real, narrow fix on its own merits (it's independently verified and correct) —
  don't hold a good bug fix hostage to a larger unresolved architecture question.
- But do NOT let merging that narrow fix read as "the QA bounce is resolved." Re-check the
  QA rejection's SPECIFIC stated reasons against the newest PR's own scope statement. If the
  PR's own description says a cited reason is "not revisited/not in scope," the rejection
  reason still stands — post a consolidating comment naming both facts (fix merged; core gap
  still open) and bounce the TASK back to `todo`, distinct from the PR's own merge state.
- This is a variant of the existing "review-merged-pr-failed-testing-routes-to-todo" pattern's
  Third sub-pattern (a newer PR opened after a failed-testing comment) — but the exception
  ("review that PR, merge it, move to testing") only fires when the newer PR actually
  implements the requested fix. Here it explicitly does not (by its own admission), so the
  todo-bounce is correct despite a newer PR existing and being good enough to merge.
- Solution-prescribed tasks citing a "team decision" are not open for a reviewer or
  implementer to unilaterally substitute a cheaper architecture, however well that
  alternative satisfies the literal outcome tests — especially once a human has explicitly
  rejected the substitution.

## Connections to Existing Knowledge

- `knowledge/review-merged-pr-failed-testing-routes-to-todo.md` — the general pattern this
  extends (newer-PR-after-failed-testing exception and its limits).
- `knowledge/a client-soft-nav-and-react-island-forget-to-reapply-translation.md` — same
  soft-nav mechanism, a different failure mode (React islands + i18n re-application).
- `knowledge/review-task-id-tag-partial-implementation-not-full-spec.md` — sibling pattern:
  a tagged commit covering one bullet of a larger spec is not the same as covering the spec.

## Actionable Takeaways

- When a task names an explicit architecture/solution (not just an outcome), grep the newest
  PR's OWN description for scope-disclaimer language ("not in scope", "deliberate tradeoff",
  "doesn't revisit") before concluding a QA bounce is resolved — that language is often the
  reviewer's fastest, most reliable signal that the real gap is still open.
- A task can legitimately need BOTH a merge (of the real fix) AND a todo-bounce (of the
  unresolved core requirement) in the same review pass; these are not contradictory verdicts.
