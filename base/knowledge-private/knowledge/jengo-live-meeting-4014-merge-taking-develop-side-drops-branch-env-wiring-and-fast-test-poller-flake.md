---
title: jengo-live-meeting 4014 - resolving a conflict by taking develop's config drops the branch's env wiring, and a 5 ms test poller flakes 1 run in 3
source: task 4014 (PR <github-org>/jengo-live-meeting#47 + <github-org>/jengo-agi#209), conflict round 2026-09-25
type: pattern
date_integrated: 2026-09-25
tags: [jengo-live-meeting, merge-conflict, playwright, schema-version, flaky-test, node-test, semantic-conflict]
relevance_to_jengo: a review bounce of "conflicts with develop" on a long-lived branch is not a textual-only job; two of the three conflicts here hid a semantic collision that only a full test run exposed
---

# The pattern

A review said "both PRs conflict with develop, rebase, no content changes". Textually that was three files.
Semantically it was three different problems, and the tests found two of them only after the merge was already
committed-looking clean.

## 1. `git checkout --theirs <config>` on a shared harness file drops what the branch added to it

`playwright.config.js` conflicted. Develop's version was a strict improvement (overridable port + scratch dir,
runner-only wipe), so taking it wholesale looked right, and it was for the conflict hunk. But my branch had ALSO
added four `webServer.env` keys (Jengo AGI stub URL/key, callback URL, poll interval) on lines git had auto-merged
cleanly *before* the conflict was resolved, and those went with the file. Symptom: 3 of my own e2e tests
failed with the button in `data-state="failed"` immediately after the click (app not configured for Jengo AGI ->
instant 503 "not configured"), while the other 33 passed. Nothing about the failure mentions the config.

How to apply: after taking one side of a harness/config file, run
`git diff <branch-tip-before-merge> HEAD -- <file>` and confirm every line the branch had added still exists, then
re-add. A fixed port in a spec (`STUB_PORT = 34578`) beside an env-overridable port in the config is the second
half of the same trap: derive the stub port from the app port so two runs on one host cannot collide.

## 2. Two PRs both claimed the same schema version

Both branches bumped `SCHEMA_VERSION` to 6 (develop: folders v6 + calendar prefs v7). The textual conflict is one
line; the real fix is renumbering the branch's own migration (here jengo_run -> v8) and its comment. Tables are
`CREATE TABLE IF NOT EXISTS`, so the number is only a stamp, but `test/db.test.js` asserts the stamp equals the
constant. Same shape as [[jengo-live-meeting-calendar-prefs-3554-review-allowlisted-feed-carries-excluded-field-and-twin-schema-version-bump]].
Also fix the PR body: it said "Schema v6" and would have misled the deployer.

## 3. A short background-poll interval in a test service is a flake, not a speed-up

`createJengoRuns({... pollMs: 5, unreachablePolls: 3})` looked harmless because tests call `pollOnce()` by hand.
But `start()` also arms the real timer, and the default stub answers every URL with `{success, agentId}` - including
`/api/agents/public`, which the poller requires to be an array. Three "unreachable" polls in ~15 ms failed the run,
which invalidated the single-use token, so the write-back test got 401 instead of 200. It passed alone and failed
roughly 1 run in 3 in the full suite, and it was a *security* test (`a write-back can only touch its own meeting`),
so a red run tempts you to weaken it. Fix: default the test's `pollMs` to 60 s and drive polling only via `pollOnce`.
Verification recipe: loop the single file 15x (`for i in $(seq 15); do node --test --test-force-exit <file>; done`)
and count non-zero fail lines; one green run proves nothing about a timing race.

## Not part of this task's regression (do not re-diagnose)

`test/iam-only.test.js` fails with a libuv `UV_HANDLE_CLOSING` assertion at process teardown on this Windows host.
Its 5 assertions pass; it reproduces on pristine `origin/develop` (verified in a throwaway worktree with a
`node_modules` junction - remove the junction with `rmdir` BEFORE `git worktree remove --force`, or the force
removal can follow it into the real `node_modules`). Already noted in
[[jengo-live-meeting-windows-host-test-harness-quirks-and-fake-upstream-preload-3554]].

## Also useful from this session

- `gh` on this host: the ambient `GH_TOKEN` is the <ambient-account> account and cannot see <ci-account> repos. Pull the
  <ci-account> PAT from vault entry into a wrapper script that sets `GH_TOKEN` inline and never
  prints it; `gh pr edit` still fails on missing `read:org`, so patch bodies with `gh api -X PATCH repos/.../pulls/N --input file.json`.
- Merge, never rebase, even when the review comment says "rebase" (hard rule 4).
