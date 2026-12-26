---
title: TaskManager 5990 - "acceptance count 7 vs 23" was the Needs human attention view, not the Sprint screen; the meeting screenshot decided it
source: JengoWork task 5990 refinement run (board 3), meeting A8NAKO 2026-10-20, screenshots on the meeting host
type: discovery
date_integrated: 2026-10-21
tags: [taskmanager, jengowork, refinement, meeting-sourced-ticket, screenshots, duplicate-sibling, handler-outcome]
relevance_to_jengo: a meeting-extracted ticket named the wrong screen in its title and the first scoring pass built a confident hypothesis on that name; the evidence that settled it was one image on disk
---

# 5990: the screen named in a meeting-sourced ticket can be wrong - read the screenshot

## Core claims

1. The ticket said "sprint view 7 vs full board 23". The screenshot taken at that exact second (09:37:09 local, `2026-10-20T07-37-09-169Z.jpg`) shows the **Needs human attention** view (ACCEPT chip 7, Acceptance column badge 7, caption "7 of 24 acceptance-lane tasks await your verdict - 17 hidden: 14 already accepted - 3 changes requested") next to the full board's acceptance lane header (23). The Sprint screen has no acceptance-lane count at all. The first scoring comment's hypothesis (sprint view counts the current sprint only) was wrong, and it said so itself ("could not find the exact widget").
2. In the meeting, "full view" is the button on the Needs human attention screen ("switch to full view"), and "sprint view" is what the board's sprint section is called there. A transcript line like "I see seven tasks here, and now I go to full view" says nothing about which screen "here" is.
3. The 24 vs 23 gap is a parent task (epic): `HumanViewController.LoadRowsAsync` loads every work item and the acceptance summary filters on workflow stage only; `BoardView.tsx` `itemsByLane` skips `childCount > 0` (parent tasks render in a separate strip) and the lane header is `itemsByLane.get(lane.id).length`. The screenshot's Parent tasks strip shows "EPIC: Task Detail Screen" in acceptance = the 1.
4. The same complaint already had a ticket: 5725 (17-10 meeting, "~13 taken verschil"). Its first fix (PR #521, a caption) was live at the time of this meeting (screenshot footer v748) and was rejected by the owner afterwards (human_acceptance changes_requested, task back in execute backlog). A rework (draft PR #676, worktree `C:\projects\taskmanager-5725`, ~440 uncommitted lines at read time) was running while I refined 5990. So the correct refinement was not a second implementation spec but the residual slice on top of that rework.

## How to find the screenshot (do not search the disk)

- Path: `C:\meeting\transcripts\screenshots\<MEETINGCODE>\<UTC timestamp>Z.jpg`, e.g. `C:\meeting\transcripts\screenshots\A8NAKO\2026-10-20T07-37-09-169Z.jpg`. The transcript lists them as `📸 Screenshot` lines with LOCAL time (UTC+2 on 2026-10-20), the file names are UTC. `Read` shows the image.
- `<jengo-root>-live-meeting\transcripts` is a stale test directory (September data only). A `find / -name A8NAKO` ran past 60 s and had to be backgrounded; the known path above is instant.
- `get_transcript` on a 1,260-line meeting exceeds the token limit and is saved to a tool-results file; `Grep` that file (`acceptance|seven|23 tasks`) and `Read` ~60 lines around the hits. `search_transcript` with the ticket's own wording ("seven tasks acceptance full view 23") returned no match: the transcript words differ from the ticket words.

## Method that worked (refinement of a meeting-sourced bug)

1. Transcript hits, then the screenshot at the quoted second, then the code. 2. `git show origin/develop:<file>` for reads (base repo untouched). 3. `git worktree list | grep <sibling id>` and `git status` in a sibling's worktree before writing a spec: a draft PR with one stub commit can hide hundreds of uncommitted lines. 4. Pull live board items with `GET /api/boards/{id}/items` and read the JSON as UTF-8 (`encoding='utf-8'`; the default cp1252 decode fails on byte 0x90). 5. A live reproduction was impossible (acceptance lane since emptied: 0 tasks, 459 done), so the spec says "inferred from code plus screenshot" instead of claiming a repro.

## Handler outcome notes (same run)

- The prompt's `CorrelationId: dispatch-5990-...` answered 404 on `report_handler_outcome`. The id that works is the `sh-<32 hex>` in `get_task_activity`'s newest `dispatched` event ("started Jengo on demand: agent sh-... via the 'refinement backlog' lane's own automation"). First attempt with `dispatch-` produced a "not filed" comment that the second, successful call had to supersede. Read the activity log before the first call.
- `report_handler_outcome(... request_transition_to="refinement ready")` answered `moved`, and the task then sat in `quotation backlog` (the workflow engine advances out of refinement ready on its own, even though the Quote action said "switched off for this board").
- A description + name + value + intent_confidence `update_task` on a backlog task did not auto-advance it (status unchanged in the response).
- Narrowing a scope changes value: 8 -> 5 here, because the bulk of the original value is delivered by the sibling's rework; effort and urgency left alone.

## Connections

- [[taskmanager-board3-list-endpoint-is-100-per-page-scan-all-pages-before-calling-duplicate-6022]] (memory): scan siblings before calling a duplicate.
- `feedback-meeting-sourced-ticket-read-transcript-before-scoring-and-correlation-id-is-not-a-handler-run` (memory): this adds "and read the screenshot".
- `jengowork-handler-sh-correlation-id-is-in-activity-dispatched-event-report-handler-outcome-works-5968.md` (knowledge): confirmed again on 5990.

## Actionable takeaways

- A meeting-sourced bug that names a screen: open the screenshot at the quoted timestamp before forming a hypothesis; if the first comment says "could not find the widget", that is the cue.
- A bug that sounds like a sibling's: check the sibling's status, comments, worktree and PR before specifying; refine only the part its rework does not cover, and say "build on top of PR #N".
- Counting the same lane in two views: ask whether the two views share the rule for parent tasks (epics) and for filters (the board's "Me" toggle).
