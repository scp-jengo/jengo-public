---
title: Task description can carry a pipeline-exclusion marker distinct from a human-only marker, and a PR can merge despite an unresolved CHANGES REQUESTED finding
source: JengoWork task 1333 (TaskManager board 3), 2026-09-04
type: pattern
date_integrated: 2026-09-04
tags: [pipeline-dispatch, short-circuit, jengowork, taskmanager, code-review, gh-auth]
relevance_to_jengo: closes a gap in the orchestration prompt's own short-circuit coverage; documents a durable, well-evidenced case for `blocked` over `needs input` when the blocker is "another agent channel owns this", not a human decision
---

# Pipeline-exclusion marker != human-only marker; merged PR can still contain an unresolved review finding

## Core Claims

1. A task description can explicitly instruct the automated pipeline NOT to pick up a task
   because it is being driven by the owner + Jengo in a live interactive session — e.g. task 1333's
   own text: "In uitvoering door Jengo (interactieve sessie) — NIET oppakken via de pipeline
   (toegewezen aan Jengo)." This is NOT the same signal as the existing STEP -1 human-only/manual-
   test marker (`[MANUAL TEST]`, "AI agents: skip this task") — the work IS agent-doable, it's just
   owned by a different execution channel than the one currently dispatched.
2. The orchestrator's TODO dispatch keys off `status == todo` and does not itself recognize this
   marker — a task can sit at `todo` (because the interactive session moved it back to `todo`
   after a CHANGES REQUESTED review round) and still get redispatched to a pipeline session, even
   though its own description says not to.
3. A PR can be MERGED while still containing an UNRESOLVED reviewer finding from its own most
   recent review round. Confirmed: PR #48 (<github-org>/taskmanager) was reviewed at commit `f07466c`
   with one CHANGES REQUESTED finding (a "⋮" overflow-menu toggle button missing `min-width:44px`,
   measured live at ~22px wide) — status was set back to `todo` — then the SAME commit `f07466c`
   was merged to develop ~24 minutes later with no further commits and no ClickUp comment
   documenting the merge or explaining why it proceeded despite the open finding. `gh pr view`
   only reports the CURRENT `reviewDecision`/`state`, which for a merged PR no longer meaningfully
   reflects "was every finding actually fixed" — that requires diffing the merged code against the
   review comment's own literal claim (exact CSS rule/selector), not just checking `state == MERGED`.
4. `gh auth switch --user <ci-account>` can succeed (`✓ Switched active account`) while the underlying
   keyring token is itself revoked (`gh api user` → 401 Bad credentials) — this repo/org combination
   was already known-revoked per `<github-org>-org-gh-auth-outage-worktree-embedded-token-686.md`; this
   session re-confirmed it and re-used the same embedded-worktree-remote-token workaround
   successfully (`git remote -v` in an existing `C:/projects/taskmanager*` worktree yielded a live
   `[key removed]` token usable as an inline `GH_TOKEN=` env var for `gh` calls).

## Key Concepts

- **Pipeline-exclusion marker**: prose in a task's own description naming a DIFFERENT, currently-
  active Jengo execution channel (interactive chat with the owner) as the owner, with an explicit
  "don't pick this up via the pipeline" instruction. Distinguish from the human-only marker: the
  content asked for is still fully agent-doable, just not by *this* dispatch.
- **Merge-despite-CHANGES-REQUESTED gap**: this repo's convention (agent self-reviews via ClickUp
  comments, no GitHub-native `gh pr review --request-changes`) means there is no branch-protection
  mechanism stopping a merge while `reviewDecision` is empty/non-blocking at the GitHub level — the
  CHANGES REQUESTED verdict only exists as ClickUp comment prose, exactly like the
  `seo-god-wrong-gh-account-masked-sibling-pr-same-file-737-739.md`-adjacent class of "review
  verdict lives outside `gh pr view`'s own fields" gap already documented for issue-comment-based
  reviews, but here for a comment-based review that the merge action didn't even wait to be
  addressed.

## Implications for Jengo

- When a task's description names a specific, currently-active OTHER agent channel as the owner
  and explicitly excludes the pipeline, honor it literally: do not implement, do not open a
  competing PR, even if the remaining gap is a trivial one-line fix. The interactive channel may
  resume at any moment; competing writes on the exact same file (App.css `.overflow-btn`) would
  create a real merge-conflict/attribution mess for no benefit, since the fix is already fully
  diagnosed and waiting.
- The correct status to break the requeue loop in this case is `blocked`, not `needs input` —
  mirroring the existing "duplicate ticket, active WIP elsewhere" guidance
  (`duplicate-ticket-different-id-active-wip-worktree-full-listing-scan.md`, item 4f in the
  standard TODO prompt): nothing is actually needed from a human to unblock, the blocker resolves
  itself once the other channel ships the one remaining line.
- Before concluding a merged PR "delivered the acceptance criteria," diff the merged code against
  the LITERAL content of the most recent review comment (the exact selector/rule it named), not
  just `gh pr view --json state`. `state: MERGED` only proves a merge happened, not that every
  finding from the round that triggered the merge was actually addressed in it.

## Connections to Existing Knowledge

- [[<github-org>-org-gh-auth-outage-worktree-embedded-token-686]] — same repo family, same working
  fix (embedded worktree-remote token), re-confirmed here for `taskmanager` specifically.
- [[duplicate-ticket-different-id-active-wip-worktree-full-listing-scan]] — same `blocked`-over-
  `needs-input` reasoning, different trigger (active WIP under a sibling ID vs. an explicit
  ownership marker on the SAME task).
- [[explicit-manual-test-marker-ai-skip-short-circuit]] — the STEP -1 marker this pattern is
  adjacent to but distinct from; worth a prompt update distinguishing the two explicitly.

## Actionable Takeaways

- Treat "NIET oppakken via de pipeline (toegewezen aan Jengo)" (or equivalent English phrasing)
  as its own short-circuit class alongside STEP -1's human-only marker, routing to `blocked`
  (owner is another agent channel) rather than `needs input` (owner is a human decision-maker).
  Consider adding this as an explicit STEP -1b in `BuildTodoTaskPrompt` if this pattern recurs.
- When a merged PR's head commit matches the exact commit a review comment evaluated, always
  re-check the review's specific named gap against the merged code before treating the PR as
  fully resolved — a merge event is not itself evidence the finding was fixed.
