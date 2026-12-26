---
title: LOW-END BLIND SPOT branch also applies to a refinement-stage needs-input disposition, not only code verification
task: JengoWork board 6 task 585, 2026-08-26
---

## What happened

Task 585 ("[PoC-4] Offerte-intake-assistent demo") was dispatched as a fresh `backlog` refinement job. The GET response showed `status.status: "backlog"` (orderindex 0), which is below `refined`'s orderindex (2) — so the strict LIVE-STATUS GUARD trigger (orderindex >= refined's) did not fire, and a naive read would say "proceed with normal refinement."

Reading the comment thread first (mandatory per the LOW-END BLIND SPOT branch, regardless of how low the orderindex is) showed a prior session had already:
- Written a complete Definition-of-Ready-quality description (Problem/Solution/Done-when/How to test/How to review/Technical notes) — still present verbatim on the task.
- Posted a comment explicitly identifying an architecture decision only the owner can make (option a vs. option b — reuse just the LLM pattern vs. build a new mode inside jengo-live-meeting), and said "Moving to needs input until then."

But the live status was `backlog`, not `needs input`. The status-changing half of that prior session's action either never landed or was reverted by the same re-queue mechanism the LOW-END BLIND SPOT doc already documents for code tasks.

## Why the existing doc didn't quite cover this

`backlog-livestatus-guard-low-end-blind-spot-status-collapsed-to-backlog.md` frames the reconciliation as a 3-way branch keyed on a CODE verification outcome: never verified → `feedback`; verified and passed → `testing`; verified and failed → `todo`. That branch has no slot for a **refinement-stage** disposition where the "verification" isn't a test run at all — it's confirming that an open architectural question genuinely still has no answer from the owner.

## The extension

Add a 4th disposition to the same reconciliation principle: if the comment thread shows the task was already refined and correctly routed to `needs input` pending a specific named decision from the owner (per the refinement skill's own "PRE-IMPLEMENTATION HUMAN GO-AHEAD GATE" clause), and no comment since then answers that question, do NOT re-run refinement or touch the description (it's already correct and a description PUT is destructive, pitfall #8). Instead:
1. Confirm the open question is still genuinely unanswered (scan every comment after the "needs input" one for a reply).
2. Post one short reconciling comment noting the status drifted back to `backlog` and restating the still-open question in one line.
3. `PUT status="needs input"` directly — skip re-drafting anything.

This is the refinement-stage sibling of the code-verification 3-way branch: same root cause (status silently regresses to the floor while real progress sits undocumented in a comment), different resting state because the task never reached implementation in the first place.

## Reuse

Before drafting any spec for a `backlog`-status task, always read the full comment thread even when the current status is the lowest possible. A low-orderindex status proves nothing about whether real work — including a prior refinement pass — already happened.
