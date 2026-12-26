---
title: Worktree-first violation, third recurrence in ~4 days — escalated from memory entry to a mechanical protocol gate
source: a client Insights task 869ej11zv (reg-bar button style regression), 2026-08-14
type: pattern
date_integrated: 2026-08-14
tags: [worktree, hard-rule-violation, memory-system, procedural-gate, recurrence, a client-platform]
relevance_to_jengo: closes the loop flagged by worktree-allocation-recurrence-passive-memory-insufficient.md — its own final line predicted exactly this outcome and named the threshold for escalating past "another memory entry"
---

# Worktree-first violation, third recurrence — protocol escalation

## Core Claims
1. During Step 0 investigation of task 869ej11zv (a CSS-only regression fix), the actual root-cause
   diagnosis was correct and complete (identified the exact competing selector, its specificity, and
   the scoping fix) — but the fix was then written with `Edit` directly against
   `C:\projects\a client-platform\wordpress\theme\assets\css\brand-home.css`, the **base repo**, not a
   worktree. This is a third confirmed occurrence of the identical mistake class, following
   `feedback-worktree-allocation-must-precede-any-file-edit.md` (869egbcc1, a client-platform,
   2026-08-10) and `worktree-allocation-recurrence-passive-memory-insufficient.md` (JengoWork task
   211, SEO God, 2026-08-11).
2. The second doc's own closing line stated the exact condition for escalation: *"If a second
   recurrence happens after this doc, the fix needs to move from 'another memory entry' to an actual
   mechanical pre-flight check... two documented incidents in 24 hours is the threshold past which
   'write it down again' has demonstrably stopped working."* This session is that second recurrence
   (now third overall) — the threshold was met, not just approached.
3. Recovery followed the now-established pattern cleanly: `git diff <file> > <task-stamped patch>`,
   `git restore <file>` (equivalent to `git checkout --`), confirm `git status` clean, `git worktree
   add -b <branch> <path> origin/develop`, then reapply the SAME edit (not a re-derivation) inside the
   worktree. No work was lost. The recurring cost is entirely in the violation itself, not the
   recovery — each incident briefly puts a real edit into a shared base-repo working tree other
   concurrent sessions could read mid-flight.
4. Root cause (per the prior doc's own analysis, reconfirmed here): there is no seam in the natural
   task flow between "I finished investigating and know the fix" and "I am now calling Edit" — both
   feel like the same continuous action. Step 0's mandated worktree/PR search happens early and reads
   as a prerequisite-satisfied checkbox, not as something that gates the *first Edit call specifically*
   — by the time real code is being written, the search already feels "done" and the actual gating
   moment (this next tool call is a Write/Edit — is its target path under an allocated worktree?) has
   no forcing function.

## Key Concepts
- **Passive vs. mechanical gate**: a memory/rule that must be *recalled* at the right moment competes
  with task-content attention and reliably loses under investigation momentum. A mechanical gate
  doesn't need to be recalled — it fires from the shape of the action itself (target path of an
  Edit/Write call), independent of what the agent happens to be thinking about at that instant.
- **The gate condition is cheap and syntactic**: for any repo tracked in `worktrees.pool.md`'s
  convention (`C:/projects/<repo>` = base, `C:/projects/<repo>-<taskId>` = worktree), a target path
  that resolves to the bare `C:/projects/<repo>` root (no `-<taskId>` suffix) on a fresh
  ClickUp/JengoWork-dispatched implementation task is *always* wrong. This is a string check, not a
  judgment call — which is exactly why it belongs in a protocol/checklist step rather than in
  declarative memory.

## Implications for Jengo
- Added `protocols/WORKTREE_FIRST_EDIT_PREFLIGHT_GATE.md` (jengo-system-private) — a named,
  mechanical pre-flight step: immediately before the FIRST Edit/Write call of any ClickUp/JengoWork
  implementation task (not during investigation — Read/Grep/Bash reads are fine in the base repo),
  state the resolved worktree path explicitly and verify the target file's path is prefixed by it. If
  it isn't (target resolves to a bare `C:/projects/<repo>` root), STOP before calling Edit/Write and
  allocate the worktree first.
- This is explicitly a stronger intervention than a fourth knowledge-doc entry, per the prior doc's
  own prediction. If a FOURTH occurrence happens despite the new protocol file existing, the next
  escalation is not another protocol edit but investigating why the protocol itself isn't being
  consulted at the right moment (e.g., it needs to be surfaced by the orchestration prompt itself,
  not left to be recalled from `jengo-system-private/protocols/`).

## Connections to Existing Knowledge
- Directly closes the loop opened by `feedback-worktree-allocation-must-precede-any-file-edit.md` and
  `worktree-allocation-recurrence-passive-memory-insufficient.md` — same recovery mechanics, third
  confirmed cross-repo generalization (a client-platform → seo-god → a client-platform again).
- New protocol: `jengo-system-private/protocols/WORKTREE_FIRST_EDIT_PREFLIGHT_GATE.md`.

## Actionable Takeaways
- Before the first Edit/Write of any ClickUp/JengoWork-dispatched implementation task, explicitly
  name the worktree path and confirm the target file path is under it — as a distinct, named step,
  not folded silently into "now I'll implement the fix."
- Do not treat Step 0's early worktree/PR search as satisfying this gate — that search answers "does
  work already exist," not "is my very next Edit call about to land in the right place."
