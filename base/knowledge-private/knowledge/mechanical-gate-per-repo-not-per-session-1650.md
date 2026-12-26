---
title: The MECHANICAL GATE (worktree-vs-base-repo check) must re-fire on every NEW repo touched this session, not just the session's first Edit/Write call
source: JengoWork task 1650 (Password Manager board), TODO dispatch session, 2026-09-06
type: discovery
date_integrated: 2026-09-06
tags: [mechanical-gate, worktree-discipline, multi-repo-task, base-repo-edit, recurring-failure-mode]
relevance_to_jengo: any multi-repo task (sibling-PR fan-out, cross-cutting infra change) is a fresh occurrence risk for the base-repo-edit mistake even in a session that already passed the gate correctly for an earlier repo.
---

# The base-repo-edit mistake recurred a 6th time — because the gate is worded per-session, not per-repo

## Core Claims

1. The MECHANICAL GATE text in the TODO/REVIEW prompts ("BEFORE YOUR FIRST Edit/Write CALL")
   reads as a once-per-session checkpoint: satisfy it before the session's first Edit/Write,
   then proceed. On a task that touches ONE repo, that framing is fine. On a task that fans out
   sibling fixes across MULTIPLE repos (this task: passwordmanager, jengo-agi, a client-platform,
   taskmanager), the gate was correctly satisfied for the FIRST two repos (each got its own
   named worktree, confirmed via `git worktree list`/`rev-parse --is-inside-work-tree` before
   the first Edit) — then silently skipped for the THIRD repo (a client-platform), where the fix
   was Written directly into `C:/projects/a client-platform/scripts/sync-secrets-from-vault.py`,
   the bare base-repo path, with no worktree allocated at all.
2. The proximate cause: switching to a new repo mid-session *feels* like continuing an
   already-established routine ("I've been doing worktree-first all session") rather than a new
   decision point that needs its own explicit check. The gate's own wording reinforces this —
   "before your FIRST Edit/Write call" literally only describes the session's first one.
3. Caught immediately (before any commit) by habit from the same gate's own recovery
   instructions: `git diff <file> > <patch>`, `git checkout -- <file>`, confirm clean, allocate
   the worktree, `git apply <patch>` there. No work was lost, but only because the mistake was
   noticed right after the Edit call, not later.

## Implications for Jengo

- On any task where the description or DoD names 2+ repos (sibling PRs, "apply X across every
  build agent", etc.), restate the MECHANICAL GATE'S three steps explicitly for EACH repo the
  session moves to, not only once at the top of the session. Treat "I'm now about to touch a
  DIFFERENT repo than the last Edit/Write call targeted" as an equally strong trigger for the
  gate as "this is my first Edit/Write call this session."
- A cheap tripwire: before any Edit/Write call, compare the target path's repo root against the
  repo root of the PREVIOUS Edit/Write call this session. If they differ, that's a new repo —
  re-run the gate's step 2 (prove the worktree exists) before proceeding, exactly as if it were
  the session's very first call.

## Connections to Existing Knowledge

- This is the 6th confirmed occurrence of the base-repo-edit mistake (869egbcc1, JengoWork task
  211, 869ej11zv, 869ehd33b, task 798, this task) — see the MECHANICAL GATE section itself in
  the TODO/REVIEW prompt bodies (`AgentCoordinator.cs`), which already documents occurrences
  1-5. This occurrence is the first one specifically triggered by a MULTI-REPO task switching
  target repos mid-session, rather than a single-repo task skipping the gate outright.
- Sibling to [[multi-repo-task-requires-filesystem-wide-worktree-fanout]] (869eh4k19) — that
  doc is about DISCOVERING prior work across repos before starting; this one is about not
  losing worktree discipline once you're actively fanning work out across those same repos.

## Actionable Takeaways

- Proposed prompt fix (AgentCoordinator.cs, MECHANICAL GATE section): add a line clarifying the
  gate re-fires per new repo, not only at the session's first Edit/Write call. Applied in this
  same session as a small `improve: agent prompt` commit.
