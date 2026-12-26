# 5991: three meeting tasks for one screen overlap a scored umbrella; the merge needs a human

Date: 2026-10-20. Board 3 (Jengo Work). Dispatch: TODO template over a task that was really `prioritize backlog` (score-first triage). Followed the lane text; no code, branch or PR.

## What happened

- Live meeting A8NAKO: the owner said the extra lanes "disappeared" and asked for "the picture in the zip file, five columns". The meeting handler created three tasks within ~10 seconds: 5991 (umbrella), 5992 (empty draft) and 5993 (draft lane only).
- All three restate 5953 "Needs Human Attention v2" (scored V21/E21/U8/IC75 the day before, now `refinement backlog`). Its checklist is the written design: draft lane first, collapsed future-work lane, collapsed gray/red/green columns, purple Approve/Reject, plan sprint dropdown.
- The canonical spec is `diagrams/jengowork-board3-workflow-v2.md` (+ `.drawio`) in this repo, section "Needs Human Attention screen (spec)", on `origin/main`. The shared local clone had no `diagrams/` folder (it is diverged), so read it with `git show origin/main:<path>`.
- The zip picture is not attached to 5991, 5953 or 5993. The only NHA picture on the board is the older four-column one on the 5412 task (attachment `needs-human-attention-design.png`). The live transcript shows the owner reading "six columns" from the written spec while saying "five columns" about the picture, so the two are probably not the same design. The spec wins; ask him to attach the picture if it differs.
- 5991 was rewritten by the ChatGPT connector about 90 seconds after the dispatch (activity log: `edited`, title + description). The first GET still showed a placeholder title and a "locate the zip" description. Re-GET before scoring.

## Decision

Scored V21 / E21 / U13 / IC70 (same work as 5953, urgency raised because the owner re-asked two meetings in a row; intent 70 because the picture is missing and the five forks on 5953 are unresolved). Did not move it forward: three overlapping tasks in refinement and planning would produce competing PRs on one view, and agents cannot mark a task obsolete (`obsolete` is a human-only lane). Moved to `prioritize input` with the one-line ask "confirm this is the same work as the NHA v2 task so the three lane tasks can merge", suggested default: 5953 umbrella, 5993 slice 1, obsolete 5991 + 5992. Left a short cross-reference comment on 5953.

A sibling session scored and advanced 5993 at 07:55 (V8/E5/U8/IC70), which fits the suggested slicing.

## Operational facts worth keeping

- Moving a task into an input lane as Jengo unassigns the agent, and the server posts `[HUMAN-INPUT] This task is waiting on a person, but nobody is assigned`. Fix: `PUT /api/v2/task/{id}` with `{"assignees":{"add":[1]}}`. User ids: the owner 1, Jengo 2, a team member a team member 4.
- Board 3 has no `prioritized` lane; the lane names are `prioritize input` / `prioritize ready` (see the 5993 note).
- Scores go in their own PUT first (no description in it); read `.status.status` off the response before the status PUT.

## How to apply

When a meeting produces two or three tasks in a row about one screen, search the board for the umbrella before scoring (`GET /list/3/task`, filter names on two or three nouns from the title). If an already-scored umbrella exists, score the new one honestly but route the merge question to a human instead of advancing it.
