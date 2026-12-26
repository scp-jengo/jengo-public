---
title: TODO-stage explicit follow-up task whose predecessor PR is open-but-healthy — stack, don't block
source: Task 869ed27fw (seo-god, "Technical Audit: wire up remaining auto-fixes"), predecessor 869cf620x / PR #623, 2026-08-03
type: pattern
date_integrated: 2026-08-03
tags: [todo-implementation, stacked-pr, predecessor-task, blocked-status, seo-god]
relevance_to_jengo: The orchestration prompt's PROSE-DECLARED PREDECESSOR guidance says "if any upstream is not in a terminal-success status, do not create a new PR speculating the upstream's domain models — PUT status to blocked." This doc documents the case where that instruction is too blunt: an explicitly-declared follow-up task whose predecessor PR is open, mergeable, and CI-healthy (just pending human review, not stalled or in rework) should be stacked on the predecessor's branch instead of blocked, since the code to extend already exists concretely — nothing is being speculated.
---

# TODO-stage explicit follow-up — stack on a healthy open predecessor PR instead of blocking

## Core Claim
The orchestration prompt's PROSE-DECLARED PREDECESSOR short-circuit instructs: if a prose-declared
upstream isn't in a terminal-success status (`review`/`testing`/`done`/`closed`), don't implement —
set the task to `blocked` and name the upstream. This is correct for the case it's designed for:
a task that would otherwise have to *guess* at domain models/migrations/API shapes a predecessor
hasn't landed yet, where implementing anyway risks a merge collision with whichever PR lands second.

It's the wrong call for a **different, common shape**: a task explicitly filed *as* a follow-up to
a specific PR (the description literally says "Follow-up from task X, PR #Y"), where:
1. The predecessor PR is **open but healthy** — CI green (or pre-existing/unrelated failures only),
   `mergeable: MERGEABLE`, no CHANGES_REQUESTED review — i.e. genuinely just pending a human review
   slot, not stalled or mid-rework.
2. The code this task needs to extend **already exists, concretely**, on the predecessor's branch —
   there is nothing to speculate. The predecessor PR's own body may even name this follow-up task's
   ID directly (a strong signal the predecessor's author already anticipated exactly this split).

In that shape, blocking wastes a fully agent-doable task waiting on human review bandwidth for a
DIFFERENT PR, when the correct move is available immediately: build a new branch off the
predecessor's branch tip, open this task's own PR with `--base <predecessor-branch>` (not
`develop`), and let it queue for review independently. GitHub auto-retargets a stacked PR's base
to the grandparent branch when the predecessor merges and its branch is deleted — no manual
follow-up needed once that happens.

## Concrete Case
Task 869ed27fw ("wire up remaining Technical Audit auto-fixes: viewport tag, security headers,
canonical URL") explicitly opens with "Follow-up from task 869cf620x (... PR #623)" and its own
"Scope for this follow-up" section cites a specific class (`AuditFixService.cs`) and its exact
doc-comment note. `AuditFixService`/`MobileChecker`/`IndexingChecker` did not exist anywhere on
`develop` — only on `feat/869cf620x-technical-seo-audit` (PR #623, still `OPEN`).

Checked PR #623's health before deciding: `mergeable: MERGEABLE`, `reviewDecision` empty (no
CHANGES_REQUESTED), and its only CI failures were 3 pre-existing/unrelated categories the PR's own
body already documented as reproducing identically on sibling PRs #624/#628 (missing `hazina`
sibling clone in CI, Playwright dev server not starting) — i.e. genuinely just awaiting a human
review slot, not broken or abandoned.

Resolution:
```
git worktree add ../seo-god-869ed27fw -b feat/869ed27fw-viewport-canonical-autofix origin/feat/869cf620x-technical-seo-audit
...
gh pr create --base feat/869cf620x-technical-seo-audit --draft ...
```
The new PR (#631) only touched files this task actually needed to add/change (11 files, ~600
lines across 2 commits) — not a re-diff of #623's ~30 files. The PR body and the ClickUp comment
both stated the stacking explicitly ("this PR's base will need to become `develop` once #623
merges"), since GitHub gives no structural hint in the PR list that a base is a feature branch
rather than `develop`.

## Distinguishing Test: Stack vs. Block
Ask two questions about the predecessor:

| Question | Stack | Block |
|---|---|---|
| Is the predecessor PR **open** (not just the task at a non-terminal ClickUp status)? | Required | — |
| Is the predecessor PR **healthy** — mergeable, no CHANGES_REQUESTED, CI green or only pre-existing/documented-unrelated failures? | Yes → stack | No (stalled/broken/in rework) → block |
| Does this task's own scope name the predecessor's PR/files concretely (an explicit follow-up), or would implementing require guessing at not-yet-designed domain models/API shapes? | Concrete, already exists → stack | Speculative → block |

If the predecessor task itself is still at `backlog`/`planned`/`todo` with **no PR at all** yet,
there's nothing to stack on — that's still a `blocked` case (matches
`refinement-greenfield-stacked-predecessors.md`'s multi-predecessor-not-started shape, just at
TODO stage instead of refinement).

## Actionable Takeaways
1. Before honoring the PROSE-DECLARED PREDECESSOR short-circuit's default `blocked` outcome, check
   whether the upstream already has an **open PR** — not just a non-terminal ClickUp status.
2. If it does, run the same PR-health check the REVIEW-STATUS MISFIRE short-circuit already
   prescribes (`gh pr view --json mergeable,statusCheckRollup,reviewDecision`) against the
   *predecessor's* PR, not just any PR of this task's own.
3. If healthy: `git worktree add -b <new-branch> origin/<predecessor-branch>`, open the new PR with
   `--base <predecessor-branch>`, and say so explicitly in both the PR body and the ClickUp
   comment — this is the only place the base-branch relationship is visible at all.
4. If stalled/broken/no-PR-yet: fall back to the documented `blocked` behavior.

## Connections to Existing Knowledge
- `todo-stage-duplicate-ticket-stack-pr-on-sibling-branch.md` — same stacking mechanic, but
  triggered by *discovering* an undeclared duplicate-scope sibling mid-implementation. This doc's
  trigger is a task that *declares itself* a follow-up from the start — no duplicate-detection
  step needed, just a predecessor-health check.
- `refinement-greenfield-stacked-predecessors.md` / `refinement-artifacts-on-open-predecessor-pr.md`
  — the refinement-stage version of predecessor-gating; this doc is the TODO/implementation-stage
  counterpart, and the first to spell out the stack-vs-block decision test explicitly.
- `stacked-pr-base-deleted-auto-close-recovery.md` — what happens after the predecessor merges and
  its branch is deleted (this doc's "GitHub auto-retargets" follow-on state).
- [[todo-task-safe-to-duplicate-unmerged-predecessor-mechanism-when-conflict-is-textual-not-silent]]
  — adds a third option this doc doesn't name: when re-implementing the predecessor's mechanism on
  a `develop`-based branch would be GUARANTEED to raise an explicit git conflict (not risk a silent
  duplicate), duplicating outright is lower-overhead than stacking and is this repo's own
  established convention for concurrent sibling PRs on shared files.
