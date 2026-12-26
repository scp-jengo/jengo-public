---
title: ClickUp-side [F2.4] evidence gate reverts a genuinely complete task when the round's own session log file never got written
source: jengo-agi task 869em0z3d round 2 (a client Insights a client-platform, PR #1134)
type: discovery
date_integrated: 2026-08-19
tags: [jengo-agi, clickup, evidence-gate, orchestration-bug, f2.4]
relevance_to_jengo: explains a false-positive EVIDENCE GATE revert on a ClickUp (not JengoWork)
  task where the underlying fix was already correct and fully verified
---

# ClickUp-side evidence gate false revert: missing session log, not storage exhaustion

## Core Claims

1. This is a **different** root cause from the extensively documented JengoWork routing bug
   ([[jengowork-f24-evidence-gate-wrong-attachment-endpoint-459]]) — that doc is about
   `JengoWorkMonitor`'s attachment endpoints being wrong. This finding is on the **ClickUp**
   side (`ClickUpMonitor`), whose attachment route is correct, and whose
   `AttachmentUploadResult.StorageExhausted` fail-open branch (`OrchestrationService.cs:933-949`)
   is also correctly implemented and was independently reviewed as sound in
   [[jengoagi-f24-machine-verification-gate-869efw36x-pr87-opened]].
2. `EnforceMachineEvidenceGateAsync` (`OrchestrationService.cs:911-978`) only reaches the
   `StorageExhausted`/`TransientError` soft-fail-open branches if it actually attempts an
   upload — gated on `!string.IsNullOrWhiteSpace(logFilePath) && File.Exists(logFilePath)`
   (line 919). If no session log file exists at all, `uploadResult` stays at its initial
   `AttachmentUploadResult.Failed` default and the code goes straight to the harsh branch:
   revert status to `todo` + post the generic "no real evidence file attached... textual claim
   isn't enough" `[EVIDENCE GATE]` comment.
3. Confirmed on task 869em0z3d: the round-1 TODO session (opened PR #1134, posted a real,
   thorough textual-evidence comment, moved status to `review`) has **no matching
   `agent-*.log` file anywhere** under `C:\deployed\jengo-agi\logs\` — grepped the whole
   directory both by task ID and by PR number (`1134`), found nothing. The only two log files
   that mention either string are unrelated sibling-task sessions (869em0ngv) that happened to
   reference 869em0z3d/#1134 in passing.
4. Independently confirmed ClickUp attachment storage genuinely is still exhausted right now
   (`POST /task/{id}/attachment` → `{"err":"Over allocated storage","ECODE":"GBUSED_005"}` on a
   live manual test) — so *if* the gate had gotten as far as attempting the upload, it would
   correctly have fail-opened per point 1. It never got that far, because there was nothing to
   upload.

## Why This Was Invisible

The `[EVIDENCE GATE]` bounce comment text is generic on this branch — it says "no real evidence
file attached... textual claim isn't enough," which reads exactly like a genuine evidence-quality
problem. There is no signal anywhere in the ClickUp comment (or in the task at all) hinting that
the actual failure was upstream of the upload attempt — a missing log file — rather than the
upload itself failing or the workspace being over-quota. A future session reading only the
ClickUp comment would reasonably conclude "the prior agent's evidence wasn't good enough" and
either add more text to the comment (won't help — the gate doesn't parse comment quality, it
requires a real attachment attempt) or waste a re-implementation pass despite the code already
being correct.

## Why the Log File Was Probably Missing

Not conclusively root-caused this session (out of scope for a a client-platform migration task —
this is a jengo-agi orchestration concern). Two most-likely explanations, neither confirmed:
- The round-1 session's log write may not have completed/flushed before the orchestrator's
  post-session evidence-gate check ran (a timing/ordering issue between session-end log
  persistence and the gate's own trigger).
- Some session-completion paths in the dispatch pipeline may not reliably produce a
  `logFilePath` at all for every session type/outcome.

Worth a dedicated jengo-agi-side investigation if this recurs on other ClickUp (not JengoWork)
tasks — check whether `AgentInstance.LogFilePath`/`WriteAgentLogAsync`'s completion is awaited
before `EnforceMachineEvidenceGateAsync` runs.

## Practical Workaround (used this occurrence)

Since the current session (round 2) *does* produce its own real log file once it completes, and
that log will contain this session's own real command output (build + migration verification),
simply re-doing the independent verification and re-submitting to `review` should let THIS
round's gate check attempt a real upload, hit `StorageExhausted`, and correctly fail open (no
revert) rather than repeating the missing-log revert. No code change was made to
`OrchestrationService.cs` this occurrence — the fix's own correctness was never in question, only
the gate's evidence-collection path, and speculatively patching orchestration code without being
able to reproduce/confirm why the log was missing risked introducing an unverified change to a
shared, already-reviewed system. If this exact pattern (bounce + genuinely no log file for the
bounced session) recurs on a future ClickUp task, that repetition would justify the deeper
jengo-agi investigation described above.

## Connections to Existing Knowledge

- [[jengoagi-f24-machine-verification-gate-869efw36x-pr87-opened]] — the gate's original design,
  its two originally-found coverage gaps (both since fixed per PR #87 merge, confirmed via
  `git log -- Services/OrchestrationService.cs`).
- [[jengowork-f24-evidence-gate-wrong-attachment-endpoint-459]] — the much more extensively
  documented **JengoWork**-side sibling bug (wrong attachment route entirely, bounces every
  JengoWork task deterministically). Different root cause, different affected task source
  (JengoWork vs. ClickUp) — do not conflate the two when diagnosing a future `[EVIDENCE GATE]`
  bounce; check which task source (ClickUp vs. JengoWork) is affected before assuming either doc
  applies.
- [[clickup-attachment-storage-exhausted]] — the underlying, still-live account-level storage cap
  this gate's `StorageExhausted` branch is designed to fail open around.

## Actionable Takeaway

Before assuming a ClickUp-task `[EVIDENCE GATE]` bounce reflects an evidence-quality problem,
check `C:\deployed\jengo-agi\logs\` for a real `agent-*.log` file matching the bounced session's
timeframe/task. If none exists, the bounce is this false-positive (missing log, not a real
deficiency) — re-verify and re-submit rather than re-implementing; the *next* session's own log
should let the gate reach its correct `StorageExhausted` fail-open branch instead.
