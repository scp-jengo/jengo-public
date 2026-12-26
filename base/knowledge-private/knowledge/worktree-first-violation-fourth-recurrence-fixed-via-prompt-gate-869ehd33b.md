---
title: Worktree-first violation, fourth recurrence — escalation resolved by moving the gate into BuildTodoTaskPrompt itself
source: a client Insights task 869ehd33b (Ownership tab change-proposal duplicate-row bug), 2026-08-16
type: pattern
date_integrated: 2026-08-16
tags: [worktree, hard-rule-violation, procedural-gate, recurrence, a client-platform, jengo-agi, agentcoordinator]
relevance_to_jengo: closes the loop `worktree-first-violation-third-recurrence-protocol-escalation-869ej11zv.md` predicted — its own escalation note named this exact next step and this session took it
---

# Worktree-first violation, fourth recurrence — escalation resolved

## Core Claims
1. During implementation of task 869ehd33b, root-cause diagnosis (a Bundle Change's approved
   "add" sub-edit being re-applied on top of an already-updated live snapshot, duplicating the
   row) was correct and complete — but the fix was then written with `Edit` directly against
   `C:\projects\a client-platform\backend\frontend\src\components\ChangeDetailsModal.jsx`, the
   **base repo**, not a worktree. This is a **fourth** confirmed occurrence of the identical
   mistake class, following 869egbcc1, JengoWork task 211, and 869ej11zv — the third of which
   (`worktree-first-violation-third-recurrence-protocol-escalation-869ej11zv.md`) already added a
   named mechanical-gate protocol file (`jengo-system-private/protocols/
   WORKTREE_FIRST_EDIT_PREFLIGHT_GATE.md`) specifically to stop this.
2. The protocol file existed, was correctly written, and was never consulted — because nothing in
   the live orchestration prompt (`AgentCoordinator.cs`'s `BuildTodoTaskPrompt`) pointed to it or
   restated it at the moment it mattered. The prompt mentions "worktree" ~100+ times across dozens
   of duplicate-detection/existing-PR edge cases, but had no hard, single, unmissable checkpoint
   positioned at the exact seam between "diagnosis is done" and "the first Edit/Write call is
   about to happen." A protocol file in `jengo-system-private/protocols/` that has to be actively
   recalled competes with task-content attention during investigation momentum and reliably loses
   — exactly what the third-occurrence doc already predicted would happen on a fourth.
3. Recovery followed the now well-established pattern: `git diff <file> > <task-stamped patch>`,
   `git checkout -- <file>`, confirm `git status --short` clean, `git worktree add <path>
   <branch>`, `git apply <patch>` inside the worktree. No work was lost; the diagnosis did not
   need to be re-derived.
4. Per the third-occurrence doc's own escalation note ("if a FOURTH occurrence happens... the next
   step is not a fourth documentation pass — it's investigating why this protocol isn't being
   consulted... candidate: surface the gate directly in the per-task orchestration prompt /
   `AgentCoordinator.cs`'s `BuildTodoTaskPrompt`"), this session did exactly that instead of
   writing a fifth passive memory/protocol entry.

## Key Concepts
- **A protocol file is still a passive gate** if nothing in the active prompt points to it at the
  moment of the risky action. Creating `protocols/WORKTREE_FIRST_EDIT_PREFLIGHT_GATE.md` in the
  third-occurrence fix looked like "moving from memory to protocol," but a protocol file that
  lives outside the orchestration prompt is functionally identical to a memory entry — both
  require the agent to *recall* to consult them mid-task, and investigation momentum reliably
  defeats that recall. The only gate that reliably fires is one embedded in the text the agent is
  already reading at the relevant moment.
- **The real fix is proximity, not restatement**: the orchestration prompt (`BuildTodoTaskPrompt`)
  already told the agent to "allocate isolated worktree for safe development" as step 2 of a
  9-step "YOUR MISSION" checklist — the rule was present, just not positioned as a hard stop
  immediately before the action it gates. Moving the same content to sit directly above "YOUR
  MISSION," phrased as an explicit named step ("before calling Edit or Write for the FIRST time
  this session, do this as a distinct step"), closes the gap a checklist item alone did not.

## Implications for Jengo
- Fixed `BuildTodoTaskPrompt` in `jengo-agi/Services/AgentCoordinator.cs` (commit 7cd1bae,
  `develop`): inserted a "MECHANICAL GATE — BEFORE YOUR FIRST Edit/Write CALL" block immediately
  before "YOUR MISSION," restating the 3-step check (state the worktree path → check the target
  path against it → STOP if it resolves to the bare base-repo root) and the recovery sequence
  inline, so the agent reads it at the exact seam where the violation has recurred four times.
  Build verified clean (0 errors, 0 warnings) before push.
- `BuildReviewTaskPrompt` (same file, `AgentCoordinator.cs`) was named alongside
  `BuildTodoTaskPrompt` in the original escalation note as a candidate for the same fix — review
  tasks that push a fix to an existing PR branch have the identical seam (diagnose the reviewer's
  ask → check out the branch → first Edit/Write call). Not yet patched this session; still open.
- If a FIFTH occurrence happens despite this prompt-level gate existing, the next escalation is
  not a further prompt restatement — it's asking whether the gate text itself is being skipped
  (e.g. truncated context, a summarization boundary landing between the gate and the first
  Edit/Write call) rather than assuming another wording pass will help.

## Connections to Existing Knowledge
- Direct continuation of `worktree-first-violation-third-recurrence-protocol-escalation-869ej11zv.md`
  and, before it, `feedback-worktree-allocation-must-precede-any-file-edit.md` and
  `worktree-allocation-recurrence-passive-memory-insufficient.md` — same recovery mechanics, same
  mistake class, fourth cross-session/cross-repo confirmation.
- Modified: `jengo-agi/Services/AgentCoordinator.cs` (`BuildTodoTaskPrompt`).
- Still references: `jengo-system-private/protocols/WORKTREE_FIRST_EDIT_PREFLIGHT_GATE.md` (kept
  as the canonical written statement of the rule; the prompt-level gate is now the enforcement
  mechanism, not a replacement for the protocol doc).

## Actionable Takeaways
- When a hard-rule violation recurs after a knowledge-doc fix, check whether the fix actually
  landed somewhere the agent reads at the moment of risk — a new protocol/knowledge file by itself
  is not enforcement, only documentation. The enforcement layer for an orchestration agent is the
  text of the prompt it is executing right now.
- `BuildReviewTaskPrompt` still needs the equivalent gate — flagged here as the next concrete
  step rather than left implicit.
