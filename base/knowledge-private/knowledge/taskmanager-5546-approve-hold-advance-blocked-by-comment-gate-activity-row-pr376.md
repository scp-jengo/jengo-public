---
title: TaskManager 5546 - approving an advance hold did not advance the task: the verdict comment was a TaskComment, the comment gate reads Commented activity rows
source: JengoWork task 5546 review dispatch, 2026-10-14 (PR #375 bundle, fix PR #376)
type: discovery
date_integrated: 2026-10-14
tags: [taskmanager, review, comment-gate, advance-hold, confidence, activitylog]
relevance_to_jengo: Any new code that writes a TaskComment directly will not satisfy the comment gate; and a test that asserts "no move" can be passing only because a gate silently refused the move.
---

# What happened
PR #375 (a sprint bundle merged straight to develop) added OnHoldApprovedAsync so Approve on a hold continues the task. It shipped with no test of the advance. Writing one (task in Review, review_confidence 60, human approves) showed the task stayed in Review: TryAdvanceAsync runs the gate cascade as an agent-like actor, and the comment gate (VerifyGateService.HasQualifyingCommentAsync) only counts ActivityLogs rows with Action=Commented by that user since the lane was entered. The approve handler added a TaskComment row only.

# Fix (PR #376)
Log the verdict as a Commented activity in ResolveAdvanceHold. New Review-lane test; the old ExplicitApproveAndReject test asserted "approve never moves" and had only passed because the comment gate refused the move, so it was updated (reject half uses a fresh task).

# Review rule
When a merged change claims "after X the task advances", run the real endpoint in a test and read the comments the advance leaves behind: a best-effort advance reports why it stayed ("blocked by the comment gate") instead of failing.
Also: editing .cs files with Python open()/write on Windows silently converts LF to CRLF and rewrites the whole file (whole-file merge conflicts); read and write with newline=''.
