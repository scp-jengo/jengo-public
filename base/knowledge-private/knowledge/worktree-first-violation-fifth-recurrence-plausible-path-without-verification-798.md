---
title: Worktree-first violation, fifth recurrence — a correctly-named path was trusted without verifying the worktree was actually allocated
source: JengoAGI task 798 (rate-limit auto-probe jitter scheduler), 2026-08-28
type: pattern
date_integrated: 2026-08-28
tags: [worktree, hard-rule-violation, procedural-gate, recurrence, jengo-agi, agentcoordinator, mechanical-gate]
relevance_to_jengo: this is the exact scenario worktree-first-violation-fourth-recurrence-fixed-via-prompt-gate-869ehd33b.md pre-planned for — "if a FIFTH occurrence happens despite this prompt-level gate existing, the next escalation is not a further prompt restatement — it's asking whether the gate text itself is being skipped"
---

# Worktree-first violation, fifth recurrence

## Core Claims
1. During implementation of task 798, the MECHANICAL GATE text (added to `BuildTodoTaskPrompt`
   after the fourth occurrence, 869ehd33b) was present in context and had already been read this
   session — yet the first `Write` call still targeted `<jengo-root>-agi-798\Services\
   RateLimitAutoProbeSchedulerService.cs`, a path that had never been created via `git worktree
   add`. Caught one turn later (self-triggered, not prompted), before any further work happened —
   `git status` inside the directory returned "fatal: not a git repository."
2. This is a DIFFERENT failure sub-mode than occurrences 1-4, not a repeat of the same one. In all
   four prior occurrences (869egbcc1, JengoWork task 211, 869ej11zv, 869ehd33b), the violated path
   was the bare base-repo root — `C:\projects\<repo>` with no task-ID suffix at all — which the
   gate's step 3 explicitly names as the disqualifying pattern ("If the target path is the bare
   base-repo root ... STOP"). Here the path was correctly SHAPED — `<jengo-root>-agi-798`,
   matching the exact naming convention every real worktree in this repo uses — it just didn't
   exist yet. The gate's own step 2 ("Check the actual file path you are about to pass to
   Edit/Write against that worktree path") was performed, but only as a string-shape comparison
   ("does this look like `<repo>-<taskId>`?"), never as a check that the directory is a real,
   `git worktree add`-registered worktree.
3. Recovery was trivial, simpler than the git-diff/patch/reapply sequence the gate itself
   documents: since the target directory was never a git repo, the new file had zero tracked
   history to protect. `cat` the stray file to a backup as a safety net, `rm -rf` the stray
   directory, `git worktree add -b <branch> <correct path> origin/develop`, re-run the same
   `Write` call verbatim at the now-real worktree path. No `git checkout --`/patch-apply dance was
   needed because nothing was ever inside a git working tree to begin with.
4. The gate DID fire — just one message later than intended. The fourth-occurrence doc's own
   speculation ("truncated context, a summarization boundary landing between the gate and the
   first Edit/Write call") was NOT what happened here; the gate text was fully present and fresh.
   The actual gap is narrower and mechanical: the gate's step 2 never explicitly says HOW to check
   "is this an allocated worktree" — it's phrased as a path comparison, which a correctly-shaped-
   but-nonexistent path passes trivially. Nothing in the gate text says "run `git worktree list`
   /`git status` and confirm this path is actually registered" before the first Edit/Write.

## Key Concepts
- **A plausible path is not a verified path.** Once an agent has done this task type dozens of
  times, the worktree path convention (`<repo>-<taskId>`) becomes fluent enough to type from
  memory/pattern before the corresponding `git worktree add` call has actually happened —
  especially when there's a natural-feeling gap between "I've decided what file to create" and
  "I've run the setup command for where it goes." The mistake is not forgetting the convention;
  it's skipping the verification step because the convention makes the path look self-evidently
  correct.
- **String-shape matching does not substitute for an existence/registration check.** The gate's
  step 2 needs to be a literal command run (`git worktree list | grep <taskId>`, or `git -C
  <path> rev-parse --is-inside-work-tree`), not a mental comparison of two path strings.

## Implications for Jengo
- Refine the MECHANICAL GATE block in `jengo-agi/Services/AgentCoordinator.cs`'s
  `BuildTodoTaskPrompt` (and `BuildReviewTaskPrompt`, still unpatched per the fourth-occurrence
  doc's own open item) so step 2 explicitly names a command to run, not just a path comparison:
  `git worktree list | grep <taskId>` (or equivalent) BEFORE the first Edit/Write, not a
  string-shape eyeball check. Landed this session (commit on `develop`, direct per Step D of the
  MANDATORY FINAL STEP self-improvement convention — see AgentCoordinator.cs history).
- If a SIXTH occurrence happens after this refinement, the question shifts again: is the
  verification command itself being skipped (same class of gap as here), or is it being run and
  its output misread? At that point the fix probably needs to move from prompt text to an actual
  tool-level guard (e.g. a pre-Write hook that greps the target path against a live `git worktree
  list` snapshot) rather than a fifth wording pass — prompt text has now been iterated on twice
  (869ehd33b, this doc) without fully closing the gap, which is the same "documentation isn't
  enforcement" lesson the fourth-occurrence doc already drew, one level deeper.

## Connections to Existing Knowledge
- Direct continuation of `worktree-first-violation-fourth-recurrence-fixed-via-prompt-gate-869ehd33b.md`,
  `worktree-first-violation-third-recurrence-protocol-escalation-869ej11zv.md`,
  `worktree-allocation-recurrence-passive-memory-insufficient.md`, and
  `feedback-worktree-allocation-must-precede-any-file-edit.md` — same mistake class, fifth
  cross-session confirmation, first occurrence where the gate text was present and read but the
  verification step was under-specified rather than absent or unconsulted.
- Modified: `jengo-agi/Services/AgentCoordinator.cs` (`BuildTodoTaskPrompt`).

## Actionable Takeaways
- When restating a "check X before doing Y" gate, prefer naming the exact command that proves X
  over a comparison an agent can satisfy by eyeballing string shape alone. This applies beyond
  worktree checks — any gate phrased as "check A against B" where A and B are both strings the
  agent itself generates is vulnerable to the same failure: the agent's own pattern-matching
  fluency makes a plausible-but-unverified answer feel like a verified one.

## Update 2026-09-07 — the open question above is answered (seventh recurrence, task 2930)

The named-command fix landed here did NOT prevent a further occurrence. Task 2930 read this
exact upgraded gate text (naming `git worktree list | grep <taskId>` explicitly) and still
skipped it before the first Write call. See
`worktree-first-violation-seventh-recurrence-named-command-skipped-not-misread-2930.md` for the
full account — the conclusion is that prompt-text iteration on this specific gate has hit a
ceiling, and the next escalation belongs at the tool/hook layer (a `PreToolUse` hook checking
Edit/Write targets against a live `git worktree list`), not a further wording pass.
