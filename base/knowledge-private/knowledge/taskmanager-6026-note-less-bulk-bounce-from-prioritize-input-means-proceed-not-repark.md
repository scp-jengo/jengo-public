# TaskManager 6026: a note-less bulk bounce out of prioritize input means "proceed", not "park again"

Date: 2026-10-20. Board 3 (Jengo Work), meeting A8NAKO duplicate cluster.

## What happened
- Earlier pass scored 6026 (V5/E5/U3/IC70) and parked it in `prioritize input` with a close-as-duplicate ask (Save half of 6002).
- At 09:50:43-45Z one UI/API session ("a team member -jengo", channel api_key) moved FOUR parked duplicate cards (6019, 6022, 6026, 6027) from `prioritize input` to `prioritize backlog` with no comment, and in the same minute pushed the originals (6002, 6018) to `schedule ready`. The automatic fire retry (task 5524) replayed 6026's hop at 10:15Z, which is what the dispatch header names ("Moved by Automatic fire retry").
- `GET /api/items/{id}/activity` showed the real mover; the comment thread had no answer.

## Decision
Same rule as the 5447 second dispatch: an explicit ask followed by a note-less move back = the human does not want to answer, finish the lane forward. Did not park a second time.
Scores were already set and kept (no new information); one TL;DR comment (30344) said so, kept the overlap with 6002 as "build together, shared Effort 5", left the open point for refinement; `PUT status="prioritize ready"` returned 200 and auto-advanced to `schedule backlog`. No worktree, PR or code.

## Reuse
1. Read the activity log before trusting the dispatch header's mover.
2. When the same mover bounced several sibling cards in one minute, it is a batch decision, not a per-card answer.
3. Do not re-score from a bounce alone; do not set implementation_confidence from a no-code run.
4. Related: taskmanager-5447-accepted-task-moved-back-by-human-without-note-fire-retry-label-is-the-replay-not-the-mover.md, taskmanager-fire-retry-replays-stale-fire-parked-accepted-task-dragged-back-5621-5974.md.
