# TaskManager 6030: "show assignee faces on the attention screen" - the faces already render, the data is empty by design

Date: 2026-10-20. Board 3 (JengoWork), meeting A8NAKO. Dispatched with the TODO template at `prioritize backlog`; handled as score-first triage (no worktree, no PR, no code).

## Finding
- The ticket claims the Needs human attention screen lacks assignee faces. On `origin/develop` it does not: `HumanAttentionView.tsx` renders up to 3 `Avatar` (16px, class `hv-avatars`) in every card footer and on waiting-on tasks; `HumanViewController.cs` fills `Assignees` for every card.
- The meeting transcript is a self-correction, not a request: the owner says "we need to have the faces here too" and then "And actually, we have that. We have it here in the top, and we have..." (trails off). The ticket author (an LLM over the transcript) kept only the first half.
- Live `GET /api/human-view`: only 36 of 415 cards have an assignee (input 35/269, approval 0/34, acceptance 1/112). That is why the screen looks face-less.
- It is by design: `HumanInputLaneEntry` (task 5407) drops agent assignees when a task enters a human-input lane and deliberately picks nobody; a `[HUMAN-INPUT]` system note asks someone to assign a person.
- Remaining real gaps vs the board: 16px vs 22px avatars, no "+N" overflow, no "unassigned" marker, assignee filter at the top is a text dropdown without faces.

## Decision
V3/E2/U3/IC45, parked in `prioritize input` with a one-line A/B/C ask (A close as shipped, B polish only [default], C polish + assign a responsible person on human-input lane entry), the owner assigned.

## Reuse
- Before scoring a "feature X is missing in view Y" ticket: grep the render site on develop AND count real rows in the live API. "UI exists but data is empty" looks identical to "UI missing" in a meeting.
- A meeting remark that ends in a self-correction ("actually, we have that") must be read to the end before it becomes a ticket premise. Same family: read the transcript before scoring (see the meeting-sourced-ticket feedback note).
- The `[HUMAN-INPUT]` note lands right after the agent ask and displaces it on the card (task 5999); repost the one-line ask as the newest comment.
