# Prioritize lane: a note-less human move back from prioritize input = decide with a stated default, do not re-park (task 5995)

Date: 2026-10-20. Board 3 (JengoWork). Extends the 5447 "second note-less move = finish forward" rule to the prioritize lane.

## What happened
- 07:54Z: first pass scored 5995 V5/E5/U3/IC40 and parked it in `prioritize input` with an A/B question (Sub-tasks section vs the new-task form), the owner assigned.
- 09:50:45Z: an API key moved it `prioritize input -> prioritize backlog`. No comment, no answer to A/B (`GET /api/items/5995/activity`).
- 11:17Z: "Automatic fire retry (task 5524)" replayed the failed fire and dispatched a TODO-template run. The header names the retry, not the mover; the activity log names the mover.

## Decision
Parking again would only repeat the same question. So the run chose the reading that covers both complaints inside the Sub-tasks section (restyle + inline Add sub-task form with description and picture paste), kept the global new-task form out of scope (named as a possible separate ticket, not filed because it was only a guess), re-scored intent confidence 40 -> 55, posted one TL;DR comment saying why it did not park again and that one reply overrides the scope, then `PUT` scores (alone) and `PUT status=prioritize ready` -> response `schedule backlog` (no gate). Fresh GET confirmed status, scores and the comment.

## How to apply
- A prioritize dispatch whose activity log shows a human/API-key move out of `prioritize input` with no comment is an answer of "decide": finish forward with a stated default, never a second identical park.
- Order: board title scan, activity log, one comment (TL;DR first, comments cannot be deleted), scores PUT, then status PUT; read `.status.status` off the response.
- Status name is `prioritize ready` (auto-advances to `schedule backlog`), never `prioritized`.

## Small traps seen
- The task-stamped body file `C:/temp/comment_<id>_body.json` already existed from the earlier run on the same task; the Write tool reported "updated". Always rewrite it fully and read the first 80 characters back before the POST.
- Git Bash mangles leading-slash sparse-checkout patterns (`/logs/x` becomes `C:/Program Files/Git/logs/x`); use `MSYS_NO_PATHCONV=1`. The counter file is `logs/session-counter.txt`.

Related: taskmanager-5447-accepted-task-moved-back-by-human-no-note-fire-retry-label-is-replay-park-ask-mover (memory), feedback-meeting-sourced-ticket-read-transcript-before-scoring.
