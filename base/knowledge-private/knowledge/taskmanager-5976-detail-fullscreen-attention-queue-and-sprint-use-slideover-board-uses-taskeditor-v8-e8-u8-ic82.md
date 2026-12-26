# TaskManager 5976: why the queue's task detail is not full-screen (code map + triage)

Task 5976 (prioritize backlog -> scored V8 / E8 / U8, intent confidence 82, hopped on to schedule backlog on 2026-10-20).
the owner, live meeting A8NAKO: opening a task from "needs input" (any compact list) must look like the board's detail view - task list left, details centre, whole screen.

## Code map (<github-org>/taskmanager, origin/develop 73fd6199, frontend/src)
- Board: `BoardView.tsx` renders `TaskEditor.tsx` (full-screen overlay: header with lane name + Previous/Next, `.task-editor-lanelist` of `TaskCard`s, `TaskDetailPanel` centre, `TaskChatPanel` right, chat auto-collapsed under 1400px). `lane: Swimlane` is used only for header name/colour and the empty-lane text; `items` is that swimlane's `WorkItem[]`; board links and `QuickAddTask` are lane/board bound.
- Needs-human-attention queue (`HumanAttentionView.tsx`, task 5534) and sprint screen (`SprintsView.tsx`, task 5714 / PR 518) both open `TaskSlideOver.tsx` instead: a narrow right-hand panel around the same `TaskDetailPanel`, with an "Open full page" button that navigates to the board deep link. That is the "does not fill the screen" the owner sees.
- So the fix is reuse, not a new layout: generalise `TaskEditor` (title/colour instead of `Swimlane`, optional quick-add, link builder for cross-board items, item type narrower than `WorkItem`) and host it from those two screens. `TaskDetailPanel` only needs an `itemId`.

## Triage reasoning
- E8 not 3: `TaskEditor` is lane/board-bound and both hosts have their own tests asserting slide-over test ids.
- Sibling "Needs Human Attention view: task detail layout refactor" (V8/E8/U5, intent 76, held for approval) asks in its open question 1 whether the slide-over should open full screen - 5976 answers it; both edit different files (TaskDetailPanel vs TaskEditor/hosts).
- Draft PR #502 (epic "Task Detail Screen", 5413, task in acceptance) is a placeholder: only AGENT_PROGRESS.md, plan = full-screen slide-over, not the board layout. An epic is not implementable work; do not build on it.
- Open assumptions left in the comment: left list = the column/sprint the task was opened from (alt: whole queue); closing must land back on the same queue; chat column included ("identical").

## Mechanics seen again
- `PUT status=prioritize ready` returns 200 without `err` and the task is already at `schedule backlog` on the next read (ready lane hops on). Intent 82 >= threshold 80, so no advance hold.
- The dispatch prompt was the generic TODO-implementation template while live status was `prioritize backlog` and the lane description said "score, comment, move"; the lane description wins (see [[taskmanager-5534-todo-dispatch-at-prioritization-backlog-task-raced-to-refined-refinement-assumed-vue-stack]] and [[taskmanager-board3-prioritize-lane-status-names-renamed-prioritized-is-now-prioritize-ready-5944]]).
