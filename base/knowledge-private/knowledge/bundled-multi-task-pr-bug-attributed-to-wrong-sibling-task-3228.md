---
title: Bundled multi-task PR — a review finding can be filed on the wrong sibling task even when the underlying bug is real and correctly diagnosed
source: JengoWork task 3228 (jengo-cloud-workspace, board 31), PR #25 (bundles #3227/#3228/#3229), review session, 2026-09-11
type: pattern
date_integrated: 2026-09-11
tags: [review-checklist, bundled-pr, multi-task-pr, attribution, jengo-cloud-workspace]
relevance_to_jengo: applies to every repo/task-family that bundles several ClickUp/JengoWork
  task IDs into a single PR (this repo's own established convention — see
  jengo-cloud-workspace-foundation-pr-and-manual-deploy-1157.md) — a correct bug finding
  attributed to the wrong bundled task can leave a DIFFERENT task's thread rubber-stamped
  "already verified clean" while the bug actually lives in that task's own scope.
---

# Bundled multi-task PR: verify which sibling task's OWN scope a finding actually belongs to

## Core Claim

`jengo-cloud-workspace` PR #25 bundles three JengoWork tasks (#3227 provider detection,
#3228 registry enrichment + reboot-recovery, #3229 scriptable CLI + autostart). A prior
review session (dispatched for #3229) found a real, correctly-diagnosed bug — the
`resumeSessionId` duplicate-attach check at `portal/server.js:680` only matches
`s.exited === null`, so a `recoverable` session (`exited: -1`) never matches, letting a
second resume call spawn a duplicate `claude --resume` process — and filed it as a
CHANGES REQUESTED comment on task #3229, moving #3229 to `todo`. The session's own summary
(recorded in auto-memory) additionally stated "#3227/#3228 already verified clean."

That attribution was wrong. The affected code — `respawnRecoverable()`, the
`reattachSessions()` recoverable branch, AND the `resumeSessionId` dedup check itself at
line 675-680 — is explicitly labeled `taak #3228` in its own source comments
(`server.js:393`, `:675`, `:745`). Task #3229's own scope is only the CLI wrapper
(`workspace-cli.js`) that calls this already-existing API; the API endpoint and its
dedup/recoverable-interaction bug belong to #3228's own acceptance criteria (bullets 2 and
3 of its description). Re-reviewing #3228 independently (fresh worktree, full read of the
relevant server.js sections, 63/63 tests still passing, same unchanged commit SHA) confirmed
the bug is real and sits squarely inside #3228's own Done-when ("...i.p.v. blind nieuwe
sessies te maken") — a second resume call for an already-recoverable session does create a
blind, duplicate session, the exact failure the Done-when explicitly rules out.

## Why this matters / detection heuristic

A review dispatched for one bundled task in a multi-task PR can correctly diagnose a bug
but misfile it under whichever task happened to be under review when the bug was noticed
(often the task whose own test/repro path most directly exercises the symptom), rather than
the task that actually OWNS the affected code. When that happens, a same-session or
auto-memory summary claiming "the other bundled tasks are already verified clean" is a claim
to re-verify, not inherit — exactly like this checklist's other "prior verification claim"
checks, but at the PR-bundle level rather than the single-task level.

Detection is cheap when the codebase is disciplined about it: grep the affected file for a
`taak #<id>` / `task #<id>` style code comment near the buggy lines — if the codebase already
labels which ClickUp/JengoWork task each block of new code belongs to (this repo does, for
every task in a bundled PR), that label is the ground truth for attribution, not whichever
task's dispatch surfaced the bug during testing/exercise. When reviewing ANY task bundled into
a shared multi-task PR, even one a sibling task's thread already claims is "clean," re-derive
that specific task's own scope from its OWN description and check the code sections
implementing it for known open findings — don't trust a summary line written by a session that
was focused on a different sibling task's dispatch.

## Fix Direction / Outcome

Posted the corrected attribution on task #3228's own thread (same file:line, same fix
direction as originally proposed on #3229 — extend the check to
`s.exited === null || s.recoverable`), moved #3228 to `todo`. Both #3228 and #3229 now
correctly point at the same one-line fix; whichever gets picked up first will resolve it for
both, and the other's next review dispatch will find the fix already landed.

## Connections to Existing Knowledge

- [[jengo-cloud-workspace-resume-dedup-misses-recoverable-state-3229]] — the original,
  technically-correct bug diagnosis this doc corrects the ClickUp-task attribution of. The
  technical root-cause analysis in that doc is accurate and should not be re-derived; only the
  "which task owns this" conclusion needed correcting.
- [[jengo-cloud-workspace-foundation-pr-and-manual-deploy-1157]] — the bundled-PR convention
  this repo uses generally.
