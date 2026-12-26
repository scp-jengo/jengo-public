# TaskManager 6010 - "scrollbar not flush right + chat shown twice" = editor chat column + global chat FAB (triaged V3/E2/U3/IC65)

Date: 2026-10-20. Board 3, reported by the owner in meeting A8NAKO at 08:12 ("I don't know why this scroll bar is not completely on the right. The chat window is still there, but now we also have the chat here").

## Finding (develop 28aa8a2a, code read only, not seen live)
- The ticket guess "a panel/overlay is not unmounted when switching views" is wrong. Two deliberate features stack on the fullscreen task view:
  1. `TaskEditor.tsx` renders `TaskChatPanel` as a 310 px third column (`.task-editor-chat`, tasks 476 / 3033; auto-collapses below 1400 px, floats over the detail below 1100 px).
  2. `App.tsx` mounts `GlobalChatFab` for every non-agent user (task 5435): a fixed bottom-right button (z-index 1200) whose panel renders the SAME `TaskChatPanel` for the task registered by `TaskDetailPanel` through `useSetJengoChatCtx`.
- The scrollbar is the scroller of `.task-editor-detail` (flex:1), which ends at the left edge of the chat column, so it is never at the window's right edge. The fixed FAB also sits over that right edge.
- Removing the editor column (task 5395, soon) fixes both symptoms and leaves the FAB as the single chat entry. Task 5905 (single "Ask Jengo" button) points the same way.

## Scoring call
V3 / E2 / U3 / IC65, landed `schedule backlog` with no hold. E2 is the standalone fix (hide column or FAB while the editor is open + test); extra effort is 0 if 5395 ships first. IC 65 because the live screen was not seen and "the chat here" could have been the meeting overlay. Comment 30317 asks the schedule pass to decide it together with 5395 and close it as covered afterwards.

## Reuse
For "chat shown twice / panel overlap" tickets on board 3, check 5395, 5905, 5997/6024 (chat button vs Post button overlap, same FAB) first: they share this root cause. Do not hunt for an unmount bug.
