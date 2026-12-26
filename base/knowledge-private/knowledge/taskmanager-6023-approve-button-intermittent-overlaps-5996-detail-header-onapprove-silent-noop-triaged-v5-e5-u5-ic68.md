# TaskManager 6023 - "Approve button sometimes does not work": triaged V5/E5/U5/IC68 (2026-10-20)

Source: live meeting A8NAKO 07:44:10 ("now the approve button isn't even working, it seems. Oh, now it is"). Board 3, dispatched under the TODO template while live status was `prioritize backlog`: handled as a score-first triage (no worktree, no PR, no code). Stored V5/E5/U5/IC68 exactly as sent, one rationale comment (id 30231), `PUT status="prioritize ready"` hopped the task to `schedule backlog`. No advance hold.

## Overlap that matters

[5996 "Fix: tasks requiring approval must show explicit Approve and Reject buttons"] (plan backlog, V8/E5/U8/IC72) already carries the same quote in its "Also noted" paragraph ("Investigate why the button renders inconsistently"). 6023 is the narrower bug half of the same meeting remark. Default taken: not blocking, not an input question; refine/build the two together or as two PRs on the same files (LaneAwareTaskHeader.tsx, TaskDetailPanel.tsx).

## Candidate causes found in origin/develop (28aa8a2a), unreproduced

1. `TaskDetailPanel.tsx` `onApprove` (~l.1689): `const t = detail.transitions[0]; if (t) void changeLane(t.swimlaneId)` - a silent no-op when the task has no configured transition, no disabled state, no message. It also takes the FIRST transition, not the real forward lane (the approval inbox resolves a forward action key instead).
2. A refused move from the header: `changeLane` opens `GateBlockedDialog`, but `resolveAdvanceHold` failures go through `setError`, which renders as a plain `<div className="error">` far down the panel (~l.2066) - invisible to someone who just clicked a button at the top.
3. `ApprovalInbox.tsx` ~l.142: `approveReady = !actionsLoading && !!ca?.approveKey` - the button is disabled until the actions fetch resolves and stays disabled if no forward key exists.
4. Needs-attention cards (`HumanAttentionView.tsx` `withBusy`) do show per-card errors; not the likely silent surface.
5. The meeting task sat in an `execute input` lane, whose header (`laneType === 'human-input'`) renders only a textarea, no Approve button at all - which is 5996's complaint, so the "intermittent" button may be two different screens.

## Why IC 68 and E5

Intent is clear; the screen and failure were never captured (transcript is speech only). Effort stays at 5 because the surface is unidentified; if 5996 builds the header buttons anyway the incremental cost of 6023 drops to about 3.

## How to apply

Refinement: ask the owner (or check the detail-panel header first) which screen it was; make header Approve resolve the same forward action as the inbox, disable it with a visible reason when no target exists, and surface refusals next to the buttons. Score mechanics: values snap to 1,2,3,5,8,13 and board 3 hops `prioritize ready` -> `schedule backlog` (see taskmanager-score-pass-rationale-comment-must-use-scale-values-server-snaps-4-to-3-6-to-5-5989.md). Related triage from the same meeting: 5999, 6001, 6002.
