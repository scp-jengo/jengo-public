---
title: Task 6264 - foreign tasks on board 3 were created live during the meetings by something other than the meeting server's file flow; the classifier lead does not hold
source: JengoWork board 3 task 6264, prioritize pass (score-first), 2026-10-22
type: discovery
date_integrated: 2026-10-22
tags: [taskmanager, board-3, jengo-live-meeting, board-routing, prioritize, 6264]
relevance_to_jengo: before blaming a classifier for a misfiled ticket, compare the ticket's created-at against the meeting transcript time and the meeting server's own drafts/db; the filer may be a different component entirely
---

# What was checked (Value 8 / Effort 5 / Urgency 8 / Intent confidence 80, landed schedule backlog)

Examples named in the ticket: task 6043 (install new SSD) and task 6055 (waiting for server credentials, a client), both sitting in acceptance on board 3.

- **Timing.** 6043 was created 2026-10-20 10:29:00Z, two minutes after the SSD remark in meeting Y5AEYS (transcript 12:26:56 local = 10:26:56Z; transcript clock is UTC+2). 6055 was created 11:48:58Z, a minute before the S2NHMU end-of-meeting run (11:50:04Z). Both by the "the owner" account, straight into `draft`. Board-3 task 6041 (legit sprint UI item, meeting 4OBHWB) shows the same real-time pattern (09:38Z vs end-run 09:45Z).
- **Not the meeting server's file flow.** `C:\meeting\transcripts\meeting-<code>.md.drafts.json` for Y5AEYS and S2NHMU has no SSD or credentials item; every draft is `proposed` with `filedTask: null`; `extracted_item` in `C:\meeting\jengo.db` has no row linked to either task. The per-item classifier output is boards 6, 12 and 80 (fallback 6), never 3.
- **Not the end-of-meeting Jengo run.** `jengo_run` rows for Y5AEYS, S2NHMU, 4OBHWB and V14X8E are all `failed`: "Jengo AGI is not configured on this server (JENGO_AGI_INTAKE_URL / JENGO_AGI_INTAKE_API_KEY are missing)".
- **Conclusion so far.** A real-time creator outside the meeting server files into board 3 for legitimate and foreign items alike: a board default in that creator, not a bad classification. Candidates, unverified: an agent session reading the live transcript and calling `create_task` with board 3, or a jengo-agi path. Next step: find the calling key/session for the two create calls and the board it was told to use.

# How to re-check quickly

1. `get_task_activity` on the foreign task: `created` timestamp and author.
2. Meeting transcript time (local = UTC+2) for the quoted line; compare minutes.
3. `drafts.json` next to the transcript (`filedTask`, `targetBoard`) and `jengo_run` / `extracted_item` in `C:\meeting\jengo.db` (open read-only: `file:jengo.db?mode=ro`).
4. If all three are empty, the filer is not the meeting server.

# Connections

- [[jengo-live-meeting-per-meeting-board-classification-misfiles-mixed-topic-action-items-3036]] and [[batched-per-item-classification-over-whole-batch-classification]]: the classifier path is real and was fixed per item (3049), but it is not what filed these two.
- [[jengo-live-meeting-4790-auto-tasks-after-meeting-gap-is-trigger-and-unset-agi-env-not-jm-key]]: same unset AGI env, still unset on 2026-10-22.
- [[jengowork-board3-live-meeting-actions-task-wrong-repo-header-relative-due-date-anchor-3713]]: board 3 has carried live-meeting tickets before.
