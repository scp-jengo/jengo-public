# TaskManager 6018: "detail panel on the board" is really the attention-queue slide-over

Date: 2026-10-20. Board 3 (Jengo Work), task 6018, dispatched with the TODO template at `prioritize backlog`; treated as score-first triage (no worktree, no PR, no code). Stored V5 / E5 / U3 / IC72, one PUT (scores + `status: prioritize ready`) advanced it to `schedule backlog`.

## What was found
- Ticket text: "When clicking an item on the board, the detail panel should take the whole screen." Wrong surface. On the board a card click (`openEditor`) already opens `TaskEditor`: full-screen overlay, lane list on the left, detail in the centre, per-task AI chat on the right.
- The side panel is `TaskSlideOver.tsx` (right-hand slide-over), opened from `HumanAttentionView.tsx` (Needs human attention queue, `openSlideOver`) and from `SprintsView.tsx`. "Open full page" inside it calls `onOpenTask`.
- The A8NAKO transcript (07:22-07:24) shows the owner clicking a card in the Needs input column and saying he wants it "just like the normal Details view on the board ... list of tasks on the left ... details in the center, in the whole screen". So the target is the attention queue, not the board.
- The slide-over was added deliberately so the queue keeps filters, scroll and selection. The full-screen version should keep the queue list on the left to preserve that.

## How to apply
- Meeting-sourced tickets paraphrase; read `get_transcript(<CODE>)` before scoring (see the feedback note on meeting-sourced tickets) and grep the code for which component the user can actually have seen. Here that was a one-grep difference between "already done" and "real work".
- When refining 6018: HumanAttention cards are not board `Item`s and span boards, so reusing `TaskEditor` needs an adapter; widening the slide-over and adding a list is the cheaper route. Confirm with the owner whether the Sprints slide-over changes too.
- Read develop via `git show origin/develop:<path>`: the base clone `C:\projects\taskmanager` is on `main`, 551 commits behind.
