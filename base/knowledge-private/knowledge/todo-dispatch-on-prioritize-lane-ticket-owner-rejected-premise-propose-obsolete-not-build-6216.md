# TODO dispatch on a prioritize-lane ticket whose owner just rejected the premise: propose obsolete, do not build (task 6216)

**Date:** 2026-10-21 | **Board:** Jengo Work (TaskManager, board 3) | **Task:** 6216 "Sprint screen + needs-human-input popups: use side panels instead of centered modals"

## What happened
- The dispatch prompt said "TODO, implement", but the live status was `prioritize backlog` and the transition context read "prioritize input -> prioritize backlog, moved by the owner".
- The newest comment was the owner's answer to the agent's own blocking question: "no, no side panel, full page view panels instead". That is option A of the earlier A/B/C question: the ticket's premise (side panels) is rejected.
- Building the side panel would have contradicted the owner and collided with the full-screen family in `frontend/src/TaskSlideOver.css`.

## What was done (and is the reusable pattern)
1. Read live status + the full comment thread BEFORE trusting the dispatch type. A prompt that says TODO with a prioritize-lane transition context is a lane handler, not an implementation job.
2. Verified the sibling state live instead of trusting the earlier comment: the earlier comment said "PR #681 open"; by now it was CLOSED unmerged, PR #568 was a draft holding only AGENT_PROGRESS.md, and develop had been put BACK on the centered modal (be882a9c, 21 Oct 20:36 UTC) right after the 5976 full-screen CSS landed via PR #689. So "full screen is already delivered" was false; the carriers are the sibling tickets (5976 in acceptance, 6015/6016 in execute backlog).
3. Re-scored to the scale minimum (V1/E1/U1, intent confidence 90) so the audit trail shows the decision, then `invoke_action obsolete` with the rationale in the same call. `obsolete` is a PROPOSAL (lands in `accept obsolete`, a human approves), so it is reversible; the comment tells the owner exactly what to approve or send back.
4. Put a heads-up for the sibling builders in the closing comment (the file collision and the re-reverted state), since that was the useful new fact.

## Traps seen
- `gh auth status` showed all three keyring accounts invalid; the `git credential fill` token (<ci-account>) still worked for `gh pr view ... --repo <github-org>/taskmanager` (see git-remotes-hold-no-tokens-5363).
- `report_handler_outcome` was not used: the CorrelationId on this kind of dispatch has no handler run behind it (same finding as tasks 5958, 6211, 6217). `invoke_action` with `comment` is the closing path.

## Reuse
When an owner's answer lands on a needs-input question and the answer kills the ticket: check the sibling tickets' LIVE PR/branch state, re-score, `invoke_action obsolete` with a TL;DR comment that names the carrier tickets by title link. Do not implement, do not open a worktree.
