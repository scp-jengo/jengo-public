---
name: taskmanager-score-pass-seeded-scores-comment-post-auto-advances-lane-6082
description: "A prioritize-lane task that arrives with all four scores already seeded leaves the lane the moment the agent posts its rationale comment; the destination is not prioritize ready, so never announce one"
metadata:
  type: discovery
  task: 6082
  date: 2026-10-20
---

**Context:** JengoWork task 6082 (board 3, "Fix email delivery failure - update a mailbox password"), a Prioritize-lane score pass dispatched under the TODO template. Source: meeting Q55ZGI (the owner, 2026-10-20).

## Findings (verified by re-GET after each write)

1. **The task arrived pre-scored.** At `prioritize backlog`, zero comments, it already had value 5 / effort 3 / urgency 5 / intent_confidence 90. The meeting-action-item extraction seeds those four fields; the 90 is a default, not a judgment.
2. **The comment POST alone moved the lane.** My rationale comment (id 31004) was created at ts ...378356; the task's `date_updated` was ...378359 and a GET read `refinement backlog`. No score write and no status PUT had happened yet. Hypothesis (not isolated): the server advances a prioritize task when it has all four scores AND an agent comment, whichever lands second.
3. **The follow-up PUT still applied the fields.** `PUT {value, effort, urgency, intent_confidence: 75, status: "prioritize ready"}` returned HTTP 200 with `{"err":"transition from 'refinement backlog' to 'prioritize ready' is not in the allowed transitions configured for this lane"}`, yet intent_confidence 90 -> 75 was stored. A 200 + `err` rejects the status only.
4. **Cost:** my comment said "Moving to prioritize ready", which was already false when it landed. Comments cannot be deleted (405), so a correction comment (id 31007) was the only fix. Same class as [[taskmanager-score-pass-rationale-comment-must-use-scale-values-server-snaps-4-to-3-6-to-5-5989]], where the score PUT moved the status.

## Content finding (meeting-sourced ticket)

The transcript shows the owner already resetting the mailbox password himself, so the ticket's core action may be done. The "link the info mailbox so you guys can use it" line is ambiguous (forward / shared IMAP / JengoMail). Scored intent confidence 75 and made "test send first" the opening step of refinement. Approval-gated credentials create a human approval request when read, so do not read them in a score pass.

## How to apply

- On a prioritize dispatch, GET the task first. If value/effort/urgency/intent_confidence are all non-null, the lane is already complete and your first agent comment will move the task. Write that comment destination-agnostic ("scored V/E/U/IC, task moves on to the next lane") instead of naming `prioritize ready`.
- After the comment and the score PUT, re-GET `.status.status` and report the real lane. Do not retry the status PUT on a `transition ... not allowed` body.
- Overwrite a seeded intent_confidence with your own reading of the transcript; do not keep 90 by default.
- Board title scan and transcript read still come first: [[feedback-meeting-sourced-ticket-read-transcript-before-scoring-and-correlation-id-is-not-a-handler-run]].
