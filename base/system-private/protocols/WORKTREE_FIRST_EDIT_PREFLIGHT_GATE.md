# Protocol: Worktree-First Edit Pre-Flight Gate

**Created:** 2026-08-14, from a client Insights task 869ej11zv orchestration session.
**Purpose:** Stop a base-repo edit before it happens, on a ClickUp/JengoWork implementation task, via a
mechanical check instead of a recalled rule.

## Why this exists

Zero-Tolerance Rule 5 ("never edit base repos directly — always worktrees") and
`feedback-worktree-allocation-must-precede-any-file-edit.md` already state this rule. Both were
violated a THIRD time (869egbcc1 → JengoWork task 211 → 869ej11zv, all within ~4 days, two different
repos) despite being present in context every time. The failure is not a knowledge gap — it's that
nothing forces a check at the exact moment it matters. Investigation (Read/Grep/Bash) correctly
happens in the base repo every time; the violation is always the FIRST Edit/Write call after the fix
is understood, because that call feels like a continuation of investigation, not a new phase requiring
new setup. See `jengo-knowledge-private/knowledge/worktree-first-violation-third-recurrence-protocol-escalation-869ej11zv.md`
for the full incident history.

## The gate

Immediately before calling Edit or Write for the FIRST time in a ClickUp/JengoWork-dispatched
implementation task (Scenario A or B — not Active Debugging Mode, where working in the base repo on
the user's current branch is correct by design):

1. State explicitly what worktree path this edit targets, e.g. `C:/projects/<repo>-<taskId>`.
2. Do NOT just eyeball the path against that expected shape — RUN a command that proves the
   worktree actually exists: `git worktree list | grep <taskId>` (from inside the base repo), or
   `git -C <path> rev-parse --is-inside-work-tree`. A path that merely *looks* like the right
   shape (`C:/projects/<repo>-<taskId>`) is not evidence it was ever allocated — see the 5th
   occurrence below, where exactly this shortcut caused the miss.
3. If the target path is the bare base-repo root (`C:/projects/<repo>` with no `-<taskId>` suffix),
   OR the command in step 2 does not confirm a real allocated worktree — STOP. Do not call
   Edit/Write. Allocate the worktree first (`git worktree add -b <branch> <path>
   origin/<base-branch>`), then re-target the SAME edit at the worktree path.

The original version of this gate described step 2 as a syntactic string check ("does my target
path contain `-<taskId>`"). That is necessary but not sufficient — a plausible-looking path can
still not exist. Step 2 must be an executed command, not a mental comparison.

## If the gate is missed and a base-repo edit already landed

Recovery sequence (confirmed clean across all 4 known base-repo-edit incidents):
1. `git diff <changed file(s)> > <task-ID-stamped patch path>` — capture the edit before touching
   anything else.
2. `git restore <changed file(s)>` (or `git checkout -- <files>`) in the base repo. Confirm
   `git status --short` is clean afterward.
3. `git worktree add -b <branch> <worktree path> origin/<base-branch>`.
4. Reapply the SAME edit inside the worktree — either `git apply <patch>` (verify with `git apply
   --check` first) or redo the Edit call(s) with the worktree path as target. Do not re-derive the fix
   from scratch; the diagnosis was already correct, only the target path was wrong.
5. Continue the implementation flow normally from inside the worktree.

No work is lost by this recovery. The cost of a missed gate is entirely in the exposure window (a real
edit briefly sitting in a shared base-repo working tree other concurrent sessions could read), not in
redone work.

**Variant — the missed-gate write landed in a plausible-shaped but never-allocated directory (5th
occurrence, task 798):** if `git status` inside that directory returns "not a git repository," there
is nothing tracked to protect — skip the diff/patch dance entirely. Back up the new file(s), `rm -rf`
the stray directory, `git worktree add` for real, and recreate the file(s) there.

## Escalation note

A FOURTH occurrence (869ehd33b, 2026-08-16) happened despite this protocol file existing — root
cause was that a protocol file nobody re-reads mid-task is functionally passive. Fix: the gate text
was moved directly into `AgentCoordinator.cs`'s `BuildTodoTaskPrompt`, positioned immediately before
"YOUR MISSION," so the dispatched agent reads it at the exact seam where the violation recurs.

A FIFTH occurrence (task 798, jengo-agi, 2026-08-28) happened with the prompt-level gate present and
read — but it was a NEW sub-mode: the target path was correctly shaped
(`<jengo-root>-agi-798`), it just had never been created via `git worktree add`. The gate's own
step 2 was satisfied by a string-shape eyeball match, which a plausible-but-nonexistent path passes
trivially. Fixed by refining step 2 above (and the matching prompt text in `AgentCoordinator.cs`) to
require an executed existence check, not a mental comparison. See
`jengo-knowledge-private/knowledge/worktree-first-violation-fifth-recurrence-plausible-path-without-verification-798.md`.

If a SIXTH occurrence happens after this refinement, the question shifts again: is the verification
command itself being skipped, or run and its output misread? At that point the fix likely needs to
move from prompt text to an actual tool-level guard (e.g. a pre-Write check against a live `git
worktree list` snapshot) rather than a further wording pass.

## Connection to existing rules

- Instantiates Zero-Tolerance Rule 5 as a mechanical check rather than a restated rule.
- Complements `protocols/WORKTREE_CONCURRENT_WRITE_DETECTION.md` (that protocol covers what to do once
  inside a worktree that's already dirty from another live process; this one covers the earlier
  question of whether you're in a worktree at all before your first write).

## Source

Knowledge doc: `jengo-knowledge-private/knowledge/worktree-first-violation-third-recurrence-protocol-escalation-869ej11zv.md`
