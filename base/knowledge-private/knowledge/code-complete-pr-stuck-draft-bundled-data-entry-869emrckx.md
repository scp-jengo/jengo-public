---
title: A code-complete PR can sit stuck in draft forever when its ticket's Done-when list also requires a large, separate data-entry job — split the ticket, don't just diagnose it
source: task 869emrckx (a client-platform, category/type card i18n, 2026-08-20 watchdog dispatch)
type: pattern
date_integrated: 2026-08-20
tags: [watchdog, orchestration, task-scoping, loop-threshold, draft-pr, i18n, data-entry, anti-pattern]
relevance_to_jengo: A watchdog session that finds a looping task with an OPEN, CODE-COMPLETE, DRAFT
  PR and zero reviewer verdicts should not assume it's the F/K "hasn't been reviewed yet" false
  positive — check whether the ticket's own Done-when list bundles the code change with a large
  content/data-entry job the code alone can't satisfy. If so, the fix is splitting the ticket, not
  re-diagnosing the code.
---

# Code-complete PR stuck in draft — bundled data-entry scope

## Core Claims

1. This is a sibling pattern to [[oversized-task-scope-silent-session-death]] (task 869e3cfvp) but
   the opposite shape at the PR layer: that pattern's detection requires **zero PRs ever** and
   **only administrative comments** — a session that never even started building. Here a PR
   **does** exist, is **fully correct and complete** for the code portion of the ticket, lints
   clean, and matches the codebase's own established pattern for the fix — but the ticket's
   Done-when list also requires translating/importing a large volume of content data (in the
   observed instance: 23 categories + 103 types × 5 languages × 2 fields ≈ 1,260 individual
   translated strings) as part of the SAME PR before the ticket can advance. No single dispatch
   session's budget covers writing quality translations for over a thousand strings, so the PR
   sits in **draft** indefinitely — genuinely non-mergeable per the ticket's own criteria, but for
   a scope reason, not a code defect.
2. Detect: `gh pr view <N> --json isDraft,state,mergeable,reviews` shows an OPEN, MERGEABLE PR with
   `isDraft: true` and `reviews: []`, whose own body/commits describe the code portion as done
   ("code fix ... is done; now importing ... via the backend API" or similar) — i.e. the author's
   own words describe TWO deliverables, only one of which the commit history actually contains.
   Confirm by diffing the PR's actual file changes against the ticket's own Done-when list: if the
   code-facing acceptance-criteria lines are fully covered by the diff and only the content-data
   lines are unaddressed, this is the pattern.
3. A contributing failure mode, not the root cause but worth checking for and worth noting when
   found: if worktree naming/registration on this task was inconsistent across dispatch rounds (an
   `isolated-<taskId>` worktree never entered in `worktrees.pool.md`, alongside a differently-named
   `<repo>-<taskId>` worktree that DID become the real PR), an earlier round may have redone the
   exact same code fix from scratch in a shadow worktree, uncommitted, wasting a full dispatch
   purely on worktree-discovery failure rather than the scope problem itself. This doesn't change
   the remediation, but it's worth surfacing in the diagnosis comment since it points at a second,
   independent bug (worktree pool tracking) beyond the ticket-scoping one.

## The fix — split the ticket, ship the code, don't touch translation quality yourself

1. Verify the code portion independently before trusting the PR body's self-report: re-read the
   diff, confirm it calls the SAME helper functions already proven live elsewhere in the codebase
   (don't take "uses the existing pattern" on faith — grep for the helper's `function` definition
   and at least one other call site), run the language's lint/build check (`php -l`, `tsc`, etc.).
2. If it holds up: mark the PR ready for review (`gh pr ready <N>`) — a draft PR is generally
   invisible to review-dispatch tooling, so un-drafting it is itself often the actual unstick, not
   just a formality.
3. Rewrite the ticket's own description: mark the code-facing Done-when items done (cite the PR/
   commit), and move the data-entry Done-when items into a **new, separate ClickUp task** — not a
   deferred-scope section in the same ticket, because unlike the zero-PR pattern's v1-slice fix,
   here the code slice is not "the narrowest buildable piece of one deliverable" — it is a
   genuinely different KIND of work (content authoring) that will never be agent-doable in the same
   session budget as a code fix, no matter how it's re-sliced. Filing it as its own ticket lets it
   be worked in its own batches (the original ticket's own acceptance criteria already implied
   this: "Categories first, 2-3 spot-checked live, before the 103 types") without re-trapping every
   future code-review dispatch on this task behind a thousand-string translation job.
4. Do NOT attempt the translation content yourself as the watchdog unless you have specific
   confidence in the target languages and the volume is genuinely small (a handful of strings) —
   for a job of this size, generating hundreds of automotive-history translations in nl/de/fr/ar/zh
   in a single watchdog pass risks shipping wrong or low-quality data under time pressure, which is
   a worse outcome than leaving it correctly scoped as its own ticket for a properly-resourced
   session (or a human) to do carefully, in the batched order the ticket itself already prescribes.
5. Move the original ticket to `review` (the code portion, once split out, is a complete
   reviewable unit) — do not leave it at `todo` once the PR is ready and nothing code-side remains.

## Observed instance

**Task 869emrckx** (a client-platform, "Translate category, subcategory and type names/descriptions",
2026-08-20): 3 dispatch rounds processed, ProcessCount tripped LoopThreshold, status stuck at `todo`
since first-seen 16:03. Investigation found PR #1160 (`fix/869emrckx-category-type-card-i18n`) open,
MERGEABLE/CLEAN, `isDraft: true`, `reviews: []`, containing one commit (`fe9b9188`) that fully wired
`taxonomy-bcc_category.php`'s subcategory-card/featured-type-card/related-category-card loops and
`archive-bcc_type.php`'s era/family/transient-cache pass plus its `bi_type_lookup`/featured-type
loops to the existing `bi_get_category_name_translation()`/`bi_get_term_translation()`/
`bi_get_type_title_translation()` helpers — the exact same helpers already proven live via both
pages' hero sections. `php -l` clean on both changed files; all three helper functions confirmed to
exist via grep (two in `wordpress/theme/functions.php`, one in the plugin). The ticket's own
Done-when list additionally required translated Name+Description data for 23 categories + 103 types
in 5 languages, which no commit addressed — the PR's own body said "now importing ... via the
backend API," but no import had happened.

A second, contributing finding: an `isolated-869emrckx` worktree (never entered in
`worktrees.pool.md`) held an UNCOMMITTED, less-complete version of the identical fix (missing the
`related-category-card` loop and the `archive-bcc_type.php` transient-cache pass that the real PR's
commit covered) with file mtimes ~1.5 hours stale — a dead earlier round that independently
re-derived and redid part of the same code fix from scratch, most likely because it never
discovered the other, differently-named worktree that had already done (and, later, more
completely finished) the same job.

Remediation applied: marked PR #1160 ready for review; rewrote 869emrckx's description to mark the
code Done-when items complete and narrow scope to code-only; filed 869emucfk as the dedicated
data-entry ticket for the 23-category/103-type translation batch, explicitly citing the original
ticket's own "categories first, 2-3 spot-checked" batching guidance; moved 869emrckx to `review`.
The stale `isolated-869emrckx` worktree was left untouched (fully superseded, not worth a risky
cleanup action by a watchdog session) but flagged here for whoever next audits worktree pool
hygiene.

## Connections

- [[oversized-task-scope-silent-session-death]] — the zero-PR sibling of this pattern; same root
  cause family (a ticket's Done-when list bundles architecturally/kind-of-work-distinct deliverables
  into one PR), opposite detection shape (no PR + admin-only comments there, vs. a genuinely
  code-complete draft PR here) and a different fix mechanic (deferred-scope section in the SAME
  ticket there, vs. mandatory separate ticket here, because "small code fix" + "large content
  job" can never be re-sliced into one agent-sized v1 unit the way multiple code subsystems can).
- [[deferred-scope-followup-promise-not-filed]] — same discipline applies: the follow-up ticket must
  actually be filed, not just promised in a comment.

## Actionable takeaway

A draft PR with zero reviewer verdicts is not automatically the F/K "healthy, just not reviewed
yet" case — check whether it's a draft because the code is genuinely incomplete, or because the
TICKET conflates a complete code fix with a separate, large content/data job that was never going
to fit in the same PR or the same session budget. When it's the latter, un-draft the PR, split the
ticket, and route the data job to its own ticket rather than leaving both halves permanently stuck
behind each other.
