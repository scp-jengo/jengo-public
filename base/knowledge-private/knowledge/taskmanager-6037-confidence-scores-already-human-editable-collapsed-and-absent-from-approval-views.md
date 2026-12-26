# TaskManager 6037: confidence scores are already human-editable, the gap is findability and approval surfaces

Date: 2026-10-20. Board 3, a team member a team member, meeting 4OBHWB (09:31 UTC, one dictated line: "How do you manage to manually review the confidence score?").

## What the code shows (develop)
- Task 5447 (in acceptance) shipped click-to-edit for the four confidence scores (intent, implementation, review, AI test) in `TaskDetailPanel.tsx`: `saveConfidence`, one-field `api.setScores` PUT, a person/robot icon from the `*ConfidenceByHuman` flags (server records a human save as human-set).
- That block lives inside the `jengoDetails` CollapsibleSection, `defaultOpen={false}`, so it is invisible by default.
- `HumanAttentionView.tsx`, `ApprovalInbox.tsx`, `ApprovalsView.tsx` and `QuickTriage.tsx` contain no confidence reference at all; quick triage only edits Value/Effort/Urgency.
- The task detail panel hard-codes a threshold of 80 for the "AI reason" line (same dead end as 6011); the intent score has no reason field.

## How it was triaged
Score-first triage, no worktree/PR: V5 / E5 / U3 / IC58, comment 30395, `PUT status="prioritize ready"` landed in `schedule backlog` with no advance hold. IC is low-ish because the source is a single STT line that reads as a question, immediately followed by an unrelated topic (6001 scrollbar). Open questions left for refinement: findability vs show-on-approval-card, and whether a person's edit should count as accepting a below-threshold score (overlaps 5670).

## Reuse
- A "users cannot do X" ticket from a meeting may describe something that already exists but is hidden: grep the frontend for the field name before scoring, and say so in the first line of the comment.
- Slice 1 (un-collapse the four scores, about effort 2) is independent of slice 2 (confidence fields on the Needs Human Attention card DTO + approval views, click-to-edit reuse).
- Related: 6011 (threshold editor buried), 5670 (accept below-threshold scores), 6001 (approval screen).
