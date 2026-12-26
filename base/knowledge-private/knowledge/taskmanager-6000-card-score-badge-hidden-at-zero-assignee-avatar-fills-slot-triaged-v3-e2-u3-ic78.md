# TaskManager 6000 - score badge hidden at score 0, assignee avatar fills the slot (triaged V3/E2/U3/IC78)

Date: 2026-10-20. Board 3 (Jengo Work). Dispatched with the TODO template at `prioritize backlog` (lane auto-advance `draft ready -> prioritize backlog`); handled as score-first triage, no worktree, no PR, no code.

## Finding
the owner's report ("there is still supposed to be a score, but it decided to add the person") is explained by the card code on origin/develop (73fd6199):
- `frontend/src/BoardView.tsx` (card footer, ~line 2009): `{item.score > 0 && <span className="score-badge">...}`; the avatars (`card-avatars`) render BEFORE it in the same flex footer.
- `PriorityScore.Compute` (TaskManager.Api/Services/PriorityScore.cs) returns 0 unless Value, Urgency AND Effort>0 are all set (Value x Urgency / Effort^2), so every unscored task has score 0 and no badge.
- Lane auto-advance assigns Jengo ~1 s after a task moves into draft ready (activity row "assigned Jengo", channel api_key jengo-agi), so on a fresh unscored card the avatar becomes the first chip and looks like it sits in the score slot.
- Same `score > 0` guard in `BoardPhasesView.tsx` (~149) and `HumanAttentionView.tsx` (~730). `TaskCard.tsx` and `TasksView.tsx` always render the score, so they do not show the symptom.
- Task 6000's own data matches: value/effort/urgency null, Jengo assigned at 07:56:03.

Not seen in the live UI (no browser session); the code path plus this task's own data is the evidence.

## Estimate
V3 / E2 / U3 / IC78 (stored as sent; all on the 1,2,3,5,8,13 scale). Proposed fix: always render the score slot, muted placeholder (dash) when score is 0, placed before the avatars, in the three spots; tooltip text in en + nl (`boardView.priorityScoreTitle` exists in both); update card tests. No server change. Open and reversible: placeholder look.

## Mechanics seen again
- Single PUT with `value, effort, urgency, intent_confidence, status: "prioritize ready"` after the rationale comment: stored as sent, status auto-advanced past `prioritize ready` to `schedule backlog` (same as task 5989). IC78 passed the confidence gate; no advance hold. So the comment's "moving to prioritize ready" was one lane behind the final state; harmless, no correction posted.
- `GET /api/items/{id}/handler-runs` was empty for this task, so the prompt's `auto-6000-...` correlation id cannot be used with handler-outcome (task 5958 still open). Outcome reported as a task comment.
- Reading origin/develop with `git grep origin/develop -- <path>` after `git fetch origin develop` avoids stale base-repo working trees.

Related: taskmanager-score-pass-values-snap-to-fibonacci-scale (5989), taskmanager-5995 note, jengowork-handler-run-correlation-id-never-reaches-session (5958).
