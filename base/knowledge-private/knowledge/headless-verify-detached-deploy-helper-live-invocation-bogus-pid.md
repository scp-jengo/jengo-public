---
title: Verify a detached deploy-helper script live by invoking it directly with a bogus PID and synthetic fixtures
source: task 869egd1h6 (jengo-agi PR #80 review), 2026-08-10
type: pattern
date_integrated: 2026-08-10
tags: [review-verification, headless-verification, powershell, self-deploy, detached-process]
relevance_to_jengo: adds a concrete technique to the growing "headless verify X without a
  browser/live server" family in system-private/CLAUDE.md, specifically for the class of
  self-contained parameterized scripts a self-deploy pipeline launches as a detached process.
---

# Verify a detached deploy-helper script live by invoking it directly with a bogus PID and synthetic fixtures

## Core Claims

1. A detached helper script launched by a self-deploy pipeline (waits for the parent PID to
   exit, then mirrors a staging folder into a live target and records state) is fully
   invocable in isolation — its only external dependencies are its own `param()` block, not
   a running app instance or a real self-deploy cycle.
2. The one thing that normally forces a real wait (`while (Get-Process -Id $ProcessId) {
   ... }`) is trivially bypassed by passing a PID that does not exist — `Get-Process -Id
   999999 -ErrorAction SilentlyContinue` returns `$null` immediately, so the script proceeds
   straight to the mirror step with zero wait and zero risk of touching a real process.
3. Every other input (`-StagingPath`, `-TargetPath`, `-StateFilePath`) is just a filesystem
   path — pointing them at throwaway temp folders makes the whole script runnable end-to-end
   against synthetic fixtures with fully controlled file mtimes, with **zero** risk to the
   live deploy target, and without needing to trigger (or fake permission for) an actual
   self-deploy.
4. This lets a reviewer independently *reproduce* an implementer's own claimed test result
   (not just re-read the code and trust the claim) by constructing the exact incident shape
   (a stale-staging-DLL scenario) plus the two legitimate-success shapes, and reading the
   resulting log + state file back as ground truth.

## Architecture / Mechanism

For task 869egd1h6 (self-deploy recording a new commit sha while shipping stale binaries),
the reviewing session:

1. Built a small helper function that seeds a `{name}-staging/JengoAGI.dll` and (optionally)
   a `{name}-target/JengoAGI.dll` with hand-set `LastWriteTimeUtc` values, plus a scratch
   `-state.json` file pre-populated with an "old" `DeployedCommitSha`.
2. Invoked the real `self-deploy-helper.ps1` directly: `powershell.exe -File
   self-deploy-helper.ps1 -ProcessId 999999 -StagingPath $staging -TargetPath $target
   -TaskName "NonExistentTestTask12345" -CommitSha "NEWSHA" -StateFilePath $stateFile
   -Version "v9.9.9"`. The bogus `-TaskName` means the final `schtasks /Run` call harmlessly
   errors into the log — irrelevant to what's being verified.
3. Ran three scenarios: (a) staging DLL mtime == pre-existing target DLL mtime (the exact
   incident — a stale re-copy that already matches what's live), (b) staging DLL mtime newer
   than an existing older target DLL (normal successful redeploy), (c) staging DLL fresh, no
   pre-existing target DLL at all (first-ever deploy).
4. Read back `$stateFile`'s `DeployedCommitSha` and the script's own log file after each run.

Result: scenario (a) left `DeployedCommitSha` at the old value with the log explicitly
stating "JengoAGI.dll was NOT actually updated ... NOT recording deployed commit"; (b) and
(c) both correctly recorded `NEWSHA`. This is a real, load-bearing confirmation — not a
restatement of the implementer's own AGENT_PROGRESS.md claim, which described "an isolated
temp fixture" without showing the actual invocation or output.

## Implications for Jengo

- When reviewing a PR that changes a **detached/backgrounded** script (deploy helper, cron
  job, scheduled-task payload) invoked with `Process.Start(... UseShellExecute = true)` or
  similar, check its `param()` block first: if every parameter is a path/string/id with no
  hidden dependency on the live environment, it is directly invocable for review — don't
  settle for "PowerShell parser validates it, build is clean" as the verification ceiling.
- The bogus-PID trick generalizes to any script that gates its own start on
  `Get-Process -Id <n> -ErrorAction SilentlyContinue` — pass an ID astronomically unlikely to
  exist (`999999`) to skip the wait deterministically and safely.
- This is a review-side instantiation of the existing "no PR / ground-truth verification"
  principle in the review protocol — applied specifically to a class of artifact (a detached
  helper script) that the growing headless-verification library hadn't yet covered a pattern
  for.

## Connections to Existing Knowledge

- Sibling pattern to `self-deploy-trust-exit-code-not-freshness.md` (the implementer-side
  writeup of the same task's root cause and fix) — that doc explains *why* the bug happened;
  this one documents *how a reviewer independently re-proves the fix* without redeploying
  anything live.
- Same family as `headless-verify-internal-startup-migration-via-projectreference-console-
  harness.md` (call a method directly via a throwaway harness instead of trusting a code
  read) and `headless-httponly-cookie-csrf-verify-via-curl-cookiejar-seeded-user.md` (drive
  the real artifact through its real interface with synthetic inputs) — all three replace
  "read the code and trust it" with "invoke the real artifact and read back what actually
  happened."

## Actionable Takeaways

- Before accepting a PR's own testing claim for a script-shaped deliverable ("simulated in an
  isolated temp fixture"), check whether the script is cheaply re-invocable and re-run it
  yourself against the exact incident shape the task describes — the reviewer's independent
  run is real load-bearing evidence; the implementer's own prose description is a claim.
- For any script gated on waiting for a PID/process/lock: a nonexistent ID is the standard
  bypass for review-time invocation, not a special case worth re-deriving each time.
