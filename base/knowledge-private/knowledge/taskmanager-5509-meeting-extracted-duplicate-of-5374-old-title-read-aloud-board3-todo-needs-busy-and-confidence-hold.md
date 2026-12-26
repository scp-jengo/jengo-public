---
name: taskmanager-5509-meeting-extracted-duplicate-of-5374-old-title-read-aloud-board3-todo-needs-busy-and-confidence-hold
description: TaskManager task 5509 (stay in lane after moving a task from the detail panel) was auto-extracted from a meeting in which the owner read the OLD title of existing task 5374 aloud; the fix (PR #321) was already merged and live. Also: on board 3 todo->review/testing is refused, only todo->busy works, and a self-score under 80 puts the task on a human hold.
metadata:
  type: project
---

## What happened

Task 5509 ("keep user in same lane view after moving a task from the task detail panel", "probably one line of code") looked like fresh TODO work. It was not. Meeting 4T0QE9 (2026-10-13, 20:41 local) shows the owner scrolling the new Prioritize lane in JengoWork and reading a card title aloud: "Keep user in same lane view after moving a task from..." - that is the pre-refinement title of task 5374, whose refinement pass had rewritten the title a day earlier. The meeting extractor turned the spoken line into a new task, and 5509 then queued as TODO.

5374's fix had merged at 12:50 the same day (PR #321, merge 3e3acae): TaskEditor keeps the lane it was opened on after a move and shows a "No more tasks in <lane>" pane when the last task leaves. The live bundle already contained that string (curl the index.html, grep the hashed asset for the new i18n text), so it was deployed too.

## How it was found (cheapest first)

1. `git worktree list` in the base repo showed `taskmanager-5374` on `fix/5374-stay-in-lane-after-move` - topic words in a worktree name, not the task ID.
2. The sibling's comment thread named PR #321 and its merge.
3. The meeting transcript (`get_transcript` on the live meeting code, then grep the saved file for "lane") showed the title being read off the board, which explains the duplicate instead of just asserting it.
4. Independent check: throwaway detached worktree on origin/develop, `npm ci`, `vitest run` on BoardView.editorLane.test.tsx + TaskEditor.test.tsx = 31/31.

## Board 3 routing facts (JengoWork "Jengo Work (Task Manager)")

- `todo -> testing` and `todo -> review` both return HTTP 403 "not in the allowed transitions". `todo -> busy` works.
- From `busy`, `testing` is also refused; `review` is refused only because of the score hold: implementation_confidence below 80 means "held for human approval; agents cannot advance it".
- `busy -> feedback` needs a comment posted AFTER the move into busy (422 gate "comment"). The moves themselves are cheap; the order is: PUT busy, POST comment, PUT feedback.
- Do not raise the score to clear the hold. A session that wrote no code and cannot confirm the reporter's screen honestly scores in the 70s, and the hold is exactly the signal that sends a duplicate to the owner for a one-click approve or close.

## Reuse

For a task generated from a meeting: before any codebase work, search the board for the spoken phrase (old titles survive only in the transcript), `git worktree list` for topic words, and check whether the merged fix is live by grepping the deployed bundle for a string the fix introduced.

Related: [[jengo-live-meeting-4563-duplicate-of-4550-known-context-shortcut]] (same class: fresh-worded duplicate), task 5374 thread (PR #321).
