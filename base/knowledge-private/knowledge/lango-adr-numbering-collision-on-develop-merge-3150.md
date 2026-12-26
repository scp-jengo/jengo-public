---
title: ADR numbering collisions surface only when a long-lived review-round branch merges develop
source: Lango task 3150 (database PEP), PR #9, review round 2
type: pattern
date_integrated: 2026-09-17
tags: [lango, adr, git-merge, review-loop, multi-agent]
relevance_to_jengo: Lango's ADR convention numbers files sequentially with no reservation
  mechanism; concurrent sibling tasks can pick the same "next" number independently.
---

# ADR numbering collisions surface only when a long-lived review-round branch merges develop

## Core Claims

1. Lango's `docs/adr/README.md` numbers ADRs sequentially by whoever's session runs `ls docs/adr`
   last and picks the next integer — there is no reservation, no CI check, no central counter.
2. A task whose PR goes through a CHANGES REQUESTED round-trip (branch stays open across develop
   moving forward) is exactly the failure window: two or more sibling tasks, dispatched to
   different agents around the same time, can each independently see the same "next" ADR number
   as free and claim it in their own branch.
3. The collision is invisible until the stale branch actually merges `origin/develop` — `git
   status`/`git diff` on the stale branch alone shows nothing wrong, since each branch's own
   history is internally consistent.

## Key Concepts

- **ADR number as an unreserved shared resource.** Functionally identical to two PRs both adding
  a migration with the same numeric prefix, or two branches both claiming the same next
  incrementing ID in a table with no unique constraint — except there is no schema/CI enforcement
  at all for ADR filenames, so nothing fails loudly.
- **Review round-trip as the exposure window.** A same-day merge-and-PR task never hits this,
  because the branch is short-lived. A task that goes `todo → review → CHANGES REQUESTED → todo →
  review` accumulates real days of develop drift underneath it.

## Architecture / Mechanism

Concretely, on task 3150: PR #9 was opened claiming ADR 0031 for "the database PEP terminates
PostgreSQL." While it sat in CHANGES REQUESTED, two sibling tasks (3139 — redirects/heredocs,
3138 — break-glass) merged to develop, independently claiming 0031 and 0032 for their own ADRs.
Fixing the round-2 review comment required `git merge origin/develop` into the stale branch,
which surfaced a **three-way file conflict-plus-silent-duplicate**: `AGENT_PROGRESS.md` and
`docs/adr/README.md` conflicted textually (git flagged them), but the actual ADR content file
itself did NOT conflict — git happily kept both `0031-database-pep-....md` (mine) and
`0031-redirections-....md` (theirs) side by side with two files sharing the same number, since
git tracks paths, not the human-meaningful number embedded in the filename.

## Implications for Jengo

- **After every `git merge origin/develop` on a Lango branch that touches `docs/adr/`, run a
  duplicate-number check before committing the merge:** `ls docs/adr | grep -oE '^[0-9]+' | sort |
  uniq -d`. A non-empty result means renumber the LOSING side (the branch being merged FROM, i.e.
  the one still in-flight) to the next free integer — never renumber an ADR that's already merged
  to develop, since other content may already reference it by number.
- **When renumbering, grep the whole branch diff for every reference to the old number** — not
  just the ADR file's own header and the README index line. Doc comments (`/// See ADR 0031`),
  test file comments, and other prose in the same PR's own new files all embed the number as
  plain text with no compiler/linter to catch a stale reference after a rename. `grep -rln "ADR
  0031"` across the repo (excluding `bin`/`obj`) is cheap and catches all of them in one pass —
  but first disambiguate which files reference YOUR branch's ADR vs. an unrelated pre-existing
  ADR that happens to share the same number-as-substring risk (e.g. a different task's ADR 0031
  legitimately referenced from a THIRD file that has nothing to do with your branch).

## Connections to Existing Knowledge

- Sibling pattern to `git-fetch-two-refs-fetch-head-is-first-ref.md` and other "git surfaces state
  correctly, but only if you ask it the right question" traps in this same review-loop family.
- Distinct from `worktree-committed-vs-uncommitted-diff-base-confusion-914.md` — that's about
  diffing the wrong base; this is about a resource collision that git's own conflict detection
  cannot see because the collision key (the leading number) isn't the artifact git tracks (the
  file path).

## Actionable Takeaways

- Any repo convention that encodes an ordering/uniqueness constraint into a filename prefix
  (ADRs, numbered migrations, dated log files meant to be unique-per-day) is exactly this risk
  under concurrent branches. When resuming ANY stale review-round branch in such a repo, check
  for a same-prefix collision as a standard step of the `git merge origin/develop` routine — not
  just when a real git conflict flags it.
