# Task 6282: sprint overview screen redesign - prioritize pass (V13 / E13 / U8 / IC75)

Date: 2026-10-23. Board 1 (Jengo AGI), prioritize backlog handler pass (run 1334, retry of 5524). No code written, no PR.

## Findings
- The card is on board 1 but the screen lives in <github-org>/taskmanager (`frontend/src/SprintsView.tsx`, 915 lines; `SprintInspector.tsx`; `SprintVelocityChart.tsx` from 6080; `TaskManager.Api/Controllers/SprintsController.cs`, ~1100 lines). jengo-agi has no sprint screen (2 incidental grep hits). Siblings 5989 (mockup), 5990 (acceptance count), 6296 (double assignment), 6035, 5404 are all on board 3. Move the card to board 3 before refinement, or the agent opens the wrong repo.
- `SprintRetrospective` (frontend `api.ts`) = `generatedUtc, aiConfigured, moodBoard (ONE free-text string), aiError, stats`. The "went well / did not / improvements" split in the Done-when has no data model; improvement-to-task links need generator + storage work.
- `SprintTask` has no priority / value / effort / block reason, which mockup v2's two scored lists need.
- Mockup v2 (attachment 2366) shows header + "sprint tasks" + "available to assign" lists only; v1 (2361) had the retro panel and capacity trend. v2 text says "tasks 6282/5989", so 5989 (mockup task, plan backlog) is already delivered by these attachments.
- Reworked many times since 10-17: 5404, 5714, 6035, 6015, the 10-21 dark redesign + visual retrospective panel (349705f6).

## Scores and why
V13 (the owner flagged it live, core planning/acceptance surface, not a new capability), E13 (FE rewrite + DTO + structured retro; nearer 21 as one card, split into layout+lists / structured retro + linked tasks / suggested capacity), U8 (live review loop, nothing broken), IC75 (v2 vs v1 retro scope unresolved, no recorded sign-off, wrong board).

## Mechanics (worked first time on board 1)
- `PUT /api/v2/task/6282` with value/effort/urgency/intent_confidence (all four, Fibonacci values) -> 200, no `err`, status stayed `prioritize backlog`.
- `POST /api/items/6282/handler-outcome` with the prompt's `sh-` id, outcome completed, `transition {"laneName":"prioritize ready"}` -> 200, run `completed`, "moved to 'prioritize ready'". Board 1's lane trigger lists the lane, unlike board 94 (5663: 403 empty envelope). Exactly one agent comment (33300).
- The schedule handler then fired by itself (comment 33301, rule-based "score 0.62") and the card ended in `soon`.
- Use `MSYS_NO_PATHCONV=1`; vault key never echoed (python helper reads `vault-api.py get taskmanager`).
