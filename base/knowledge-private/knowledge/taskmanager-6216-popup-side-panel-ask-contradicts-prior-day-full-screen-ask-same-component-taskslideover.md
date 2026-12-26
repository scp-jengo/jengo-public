# Task 6216: "use side panels, not centered modals" contradicts the full-screen ask from the day before (same component)

**Date:** 2026-10-21. **Board 3 (Jengo Work), prioritize lane, score pass under the TODO template.** Outcome: V3 / E2 / U3 / IC45, moved to `prioritize input` (comment 31766).

## What happened

- Meeting 0XWLF7 (16:23 UTC): the owner said the sprint-screen popup and the needs-human-input popup are "centered", no longer side-sided. The ticket asks for side panels.
- Both "popups" are ONE component: `frontend/src/TaskSlideOver.tsx`, rendered by `SprintsView.tsx` and `HumanAttentionView.tsx`. It became a centered modal in a single CSS-only commit (`9f266a06`, a team member, 21 Oct 13:57 UTC), replacing the right-hand panel from task 5534. Reverting the look is ~20 lines of CSS, so effort 2.
- The day before (meetings A8NAKO / 4OBHWB) the same people asked for the SAME popup to open FULL screen: [[taskmanager-5976-detail-fullscreen-attention-queue-and-sprint-use-slideover-board-uses-taskeditor-v8-e8-u8-ic82]] (execute backlog, PR #681 open, draft PR #568), duplicates 6015 and 6018 ([[taskmanager-6018-details-full-screen-ticket-says-board-but-side-panel-is-attention-queue-slide-over]]). PR #681 edits the same `TaskSlideOver.css`, so whichever lands second overwrites the other.
- Decision: score honestly (IC 45 because the ask reverses the previous one) and park in `prioritize input` with one question: side panel or full screen? Offered option C (side panel for quick peeks + the existing Open full page button) as the default.

## Reusable lessons

1. **Find siblings by component, not by words.** A board title scan for "side panel / modal / popup" found the NHA and sprint tickets but NOT 5976/6015/6018, whose titles say "open full-screen". The opposite-intent ticket only surfaced via `git log -- <component css>` plus `gh pr list --state open` filtered on slide/modal/full-screen/detail. For any UI-layout ticket: grep the component file's history and the open PR list before scoring.
2. **Two meetings a day apart can ask for opposite layouts of one component.** The speaker may have been looking at an intermediate build (here the centered modal), not the version the earlier ticket describes. Say so in the question, quote the one line, and let the human pick; do not pick for them when a PR for the other direction is already open.
3. **Side ("left-sided" vs right).** The pre-9f266a06 panel was on the RIGHT (`right: 0`), the owner said left-sided. Carry that as a refinement question, not a blocker.
4. Prioritize lane mechanics reconfirmed: comment first (led with `**What I need from you:**`, one sentence <=120 chars), then ONE PUT `{status:"prioritize input", value, effort, urgency, intent_confidence}` with scale values; response had no `err`/`gate`, fresh GET confirmed, the system then added a `[HUMAN-INPUT] nobody is assigned` comment. Dispatch CorrelationId `created-<id>-<hash>` has no handler run, so no `report_handler_outcome`. See [[taskmanager-score-pass-values-snap-to-fibonacci-scale-write-comment-after-put-5989]].

Related: the meeting transcript was read before scoring, per [[feedback-meeting-sourced-ticket-read-transcript-before-scoring-and-correlation-id-is-not-a-handler-run]].
