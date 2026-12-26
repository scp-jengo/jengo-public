---
title: The MECHANICAL GATE's textual warning did not stop the mistake even on the task that is literally about worktree-reporting infrastructure
source: JengoWork task 2976 (Jengo AGI board), TODO dispatch session, 2026-09-09
type: discovery
date_integrated: 2026-09-09
tags: [mechanical-gate, worktree-discipline, base-repo-edit, recurring-failure-mode, prompt-engineering-limits]
relevance_to_jengo: the MECHANICAL GATE text has now failed to prevent the exact mistake it describes on 7 separate occasions, including this one — evidence that a purely textual mid-prompt warning is a weak control against an in-the-moment habit, however clearly worded.
---

# 7th occurrence of the base-repo-edit mistake — happened on the very task about worktree self-reporting

## Core Claims

1. Task 2976 ("have dispatched agent sessions report their real worktree path back to the
   coordinator") required editing `Services/AgentCoordinator.cs` in jengo-agi. After correctly
   investigating in the base repo (Read/Grep, per the HEADLESS SESSION WARNING's own guidance
   to do all investigation in the foreground), the first `Edit` call — adding a new
   `BuildWorktreeReportInstruction` helper method — was made directly against
   `<jengo-root>-agi/Services/AgentCoordinator.cs`, the bare base-repo path, with **zero**
   worktree allocated. This is despite the MECHANICAL GATE text (which explicitly names 5 prior
   occurrences: 869egbcc1, JengoWork task 211, 869ej11zv, 869ehd33b, task 798, plus a 6th
   documented separately in [[mechanical-gate-per-repo-not-per-session-1650]]) being present
   verbatim earlier in the SAME dispatch prompt this session was executing.
2. The failure mode matches the gate's own diagnosis exactly: "the violation is always the
   FIRST Edit/Write call right after the fix is understood — that call feels like a
   continuation of investigation, not a new phase requiring new setup, so nothing forces a
   check at the moment it actually matters." Locating the exact insertion point via Grep/Read
   in the base repo, then immediately calling Edit on that same open file handle, was the
   trigger — there was no repo-switch (unlike task 1650's variant), just the single most classic
   shape of the mistake the gate was written for.
3. Caught immediately after the Edit call returned (before any further edits, before staging,
   before commit) by re-reading this session's own instructions and noticing the target path
   had no `-<taskId>` suffix. Recovered per the gate's own documented procedure: `git diff` to a
   task-stamped patch file, `git checkout -- <file>` to clean the base repo, `git worktree add`
   for real, `git apply` the patch inside the new worktree. Zero work lost — the diagnosis and
   the code itself were both already correct, only the target path was wrong.

## Implications for Jengo

- This is the 7th confirmed occurrence across the project's history, and the first one where
  the offending session had ALREADY read the gate's full text (including its explicit list of
  prior occurrences) in the same context window, on the same turn, minutes before violating it.
  That rules out "the warning wasn't visible/salient enough" as the remaining failure
  mechanism — the text was read, understood, and still didn't fire as an interrupt at the
  moment of the actual tool call. A textual mid-prompt reminder is necessarily competing with
  the momentum of "I just found the right line, let me fix it" — reading a warning earlier in
  the prompt does not reliably re-surface at the exact moment 3000 tokens of investigation
  later when the relevant tool call is about to be made.
- This suggests the durable fix is structural, not textual: something outside the model's own
  prompt-following has to physically block or intercept an Edit/Write call whose target path
  doesn't contain a `-<taskId>` (or equivalent worktree marker) suffix, for repos where a
  worktree convention is established. Candidates for a future dedicated task (not attempted
  here — this write-up is the discovery, not the fix): a pre-tool-call hook (if the harness
  supports one) that inspects the Edit/Write target path and requires an allow-list or explicit
  override; or a git `pre-commit`/`pre-write` sanity check in the affected repos themselves that
  rejects a commit whose branch is the base branch outside of the known trunk-only repos.
  Purely adding MORE prompt text describing the failure mode again (which is what happened
  after each of the prior 6 occurrences) has a demonstrated ceiling — this occurrence is proof
  the text-only mitigation has plateaued.

## Connections to Existing Knowledge

- Sibling/continuation of [[mechanical-gate-per-repo-not-per-session-1650]] (6th occurrence,
  multi-repo variant) and the 5 occurrences documented inline in the MECHANICAL GATE section of
  `AgentCoordinator.cs` itself (869egbcc1, JengoWork task 211, 869ej11zv, 869ehd33b, task 798).
- No prompt edit was made this session to add an 8th line of textual warning — per the
  Core Claim above, that specific mitigation shape is the one already shown not to close this
  gap. Left as an open structural-fix candidate rather than papering over it with more prose in
  an already very large prompt (task 2976's own review criteria explicitly flagged these prompt
  methods as "already very large").

## Actionable Takeaways

- Do not propose a further worded-warning addition to the MECHANICAL GATE section as the fix
  for an 8th occurrence — the evidence base now shows that shape of fix has failed 7 times
  running. A future task addressing this should design and prototype a structural/mechanical
  interceptor instead (hook-based or git-based), not more prose.
