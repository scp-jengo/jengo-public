---
title: Companion cross-board task pairing is not a duplicate ticket
source: JengoWork tasks 1322 (list 1, example.com/WordPress theme) + 1324 (list 5, SEO God engineering board)
type: pattern
date_integrated: 2026-09-03
tags: [jengowork, duplicate-ticket, orchestration-prompt, seo-god, task-triage]
relevance_to_jengo: prevents misapplying the DUPLICATE-SIBLING-TICKET short-circuit to a legitimate two-task pairing, which would silently skip real required work
---

# Companion cross-board task pairing is not a duplicate ticket

## Core Claims

1. Two ClickUp/JengoWork tasks can describe the *same observed symptom* on the *same client
   site* without being duplicates of each other, when each targets a genuinely different
   codebase/repo and each task's own description explicitly cross-references the other as a
   "companion."
2. This is structurally distinct from every DUPLICATE-TICKET short-circuit already documented
   in the TODO-dispatch orchestration prompt (5d/5f/duplicate-sibling-cross-tracker) — those all
   assume exactly one of the two tickets should be implemented and the other consolidated/closed.
   A companion pair requires BOTH to ship.
3. The distinguishing signal: the task description contains explicit language like "See
   companion list5 task" or "matches the same underlying gap already flagged in list5 #N — but
   is a distinct, more fundamental defect", combined with the two tasks living on different
   `list.id` values (different boards). A same-symptom report on the SAME board/list is more
   likely a real duplicate; a same-symptom report explicitly pointing across boards is more
   likely an intentional pairing.

## Key Concepts

- **Symptom-fix task**: fixes what's user-visible on the live/client-facing surface (here: task
  1322, owner-wp-theme repo, PHP `header.php` OG-description fallback — the actual code
  path serving example.com).
- **Systemic-fix task**: hardens the underlying platform/engineering surface so the same defect
  class can't recur elsewhere (here: task 1324, SEO God's own C# backend — `MetaDescriptionGuard`
  used by every AI-generated meta-description write path, plus `AuditFixService.ExtractVisibleText`
  which is the one code path that samples raw page HTML into an AI prompt for the "Generate Meta
  Description" one-click audit fix).
- Both tasks reported the identical bug shape (raw un-curated meta description text: missing
  spacing between sentences, an unescaped `&#916;` HTML entity, literal form-field/UI labels like
  "Name Email Phone Subject Your message", abrupt truncation with no ellipsis) — but the WP theme
  and the SEO God backend are two entirely separate code paths that happened to develop the same
  defect class independently, not one bug with one fix location.

## Architecture / Mechanism

Detection sequence used this session (worked, worth reusing):
1. `git worktree list` on the repo named by the CURRENT task's own description (owner-wp-theme)
   surfaced an existing worktree/branch (`fix/1322-mdj-clean-meta-description`) for a *different*
   task ID that looked topically identical.
2. Fetched that sibling task (1322) — its own description said "See companion list5 task", and
   its `list.id` was `1`, while the CURRENT task's (1324) `list.id` was `5`. That cross-reference
   plus the differing list IDs confirmed a companion pairing, not a duplicate.
3. Read 1322's own latest comment: PR #5 already merged live via FTP, and it explicitly named the
   scope boundary ("this theme" fixed the WordPress fallback; the SEO God backend's own AI
   generation surfaces were out of scope for that PR).
4. Proceeded to implement 1324 as new, real, non-duplicate work: extended the C#
   `MetaDescriptionGuard` (HTML-unescape + sentence-aware truncation with ellipsis) and added UI
   chrome stripping to `AuditFixService.ExtractVisibleText` before it's sampled into an AI prompt.

## Implications for Jengo

- Before applying any DUPLICATE-SIBLING-TICKET short-circuit (existing prompt sections 5d/5f),
  check whether the sibling task's OWN description names the current task as a "companion" (not
  just "duplicate" or "same as") — that word choice, combined with different `list.id`s, is a
  strong signal both tickets are meant to ship independently, and blocking/consolidating one into
  the other would silently drop required work.
- A single client-visible symptom is not proof of a single fix location. When a bug can plausibly
  originate in more than one owned codebase (a WordPress theme AND a backend SaaS platform serving
  that WordPress site), check whether each codebase independently reproduces the defect class
  before assuming one merged PR closed the whole issue.

## Connections to Existing Knowledge

- Contrasts with `duplicate-ticket-cross-tracker-sibling-task-needs-input-not-propagated.md` (task
  424/390) — that case WAS a true duplicate (same scope, same board family) needing consolidation.
  This case is the opposite: same symptom, deliberately different scope, both real.
- Contrasts with `duplicate-ticket-near-identical-id-feature-shipped-under-sibling-task.md` — also
  a true duplicate case. The differentiator each time: does the sibling task's own text claim
  equivalence/duplication, or explicit complementary scope ("companion")?

## Actionable Takeaways

- When a DUPLICATE-SIBLING-TICKET check surfaces a same-symptom sibling, read its description for
  the word "companion" (or equivalent: "distinct, more fundamental defect", "addition to the same
  QA pass") before assuming consolidation is correct — implement both if the language points to
  intentional scope division across repos/boards.
