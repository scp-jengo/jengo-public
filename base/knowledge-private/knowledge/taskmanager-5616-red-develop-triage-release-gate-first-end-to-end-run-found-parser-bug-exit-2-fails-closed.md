---
title: taskmanager 5616 - red develop triaged 101 -> 2 red; the release gate's FIRST end-to-end run found its own parser bug (exit 2 failed closed)
source: JengoWork task 5616 (board 3), TODO dispatch 2026-10-15, PR <github-org>/taskmanager#415 (+ sibling #412 task 4599, subset #417)
type: pattern
date_integrated: 2026-10-15
tags: [taskmanager, develop-red, release-gate, dotnet-test, console-logger, triage, sibling-pr, throwaway-merge]
relevance_to_jengo: a gate script that has only been read, never run end to end, is not a gate; and a red suite is mostly NOT one bug - sort it into stale tests, dropped behaviour and two-features-disagree before touching code.
---

# 5616: red develop triage + release gate

## What the 101 red tests were (clean origin/develop, 2609 tests)
Three different causes, so "fix the regression" was never one fix:
1. **Stale tests after intended changes** (the majority): OIDC failure redirect now `/login-error?reason=...`; the default template ships a `next` lane so helpers that add one create two (`ToDictionary(by name)` throws in class setup and turns the WHOLE class red - one cause, ~20 tests); urgency required to create a task past backlog; gated lane names (`needs input`) need an admin to add.
2. **Behaviour dropped by a conflict-resolution merge** (code fixed, test kept): the 4680 quote endpoints were added by #368 and silently removed again by the conflict-resolved #344; the dispatch audit row (4127) had half-landed; `CheckTransitionPolicy` lost the `Notes` text in its 403 and let a passing condition bypass a `human_only` row.
3. **Two features that are each right alone and wrong together**: 4681 handler `needs_input` comment vs the 5426 one-line-ask gate (fix: the handler comment leads with the ask by construction).
Plus two tests owned by a sibling PR (#412, task 4599: two copies of the review-exit gate) - see [[taskmanager-4599-review-exit-gate-two-merged-copies-reduced-to-one-rule-contradicting-tests-pick-the-contract]].

## Method that worked
- Run each red class ALONE on a clean checkout first (seconds, deterministic) to separate real from load-flaky.
- `dotnet build --no-incremental` before judging anything in a reused worktree (stale bin/obj gave false failures before).
- Sort by cause, not by class name; one setup bug can account for a whole class.
- **Do not build a competing fix for a test a sibling PR already owns.** Prove the combination instead: throwaway detached worktree off the branch, `git merge origin/<sibling-branch>`, full rebuild + full suite. Here: this PR alone 2608/2610 (the 2 are #412's), PR + #412 = 2612/2612. Delete the worktree afterwards; nothing from it is committed.
- A same-task sibling PR that is a strict subset (#417: 2 test files) is closed in favour of the superset, with a comment, not merged first (it would only create conflicts).

## The release gate and its first run
`scripts/release-gate.py` (rebuild -> full suite -> re-run each failure alone -> PASS/FAIL, `build/release-gate.json`) was written and documented, but its first real run exited **2 "no test summary"**:
- It asks for `--logger "console;verbosity=normal"` (it needs the per-test `Failed <name>` lines). At that verbosity dotnet test prints a `Total tests: N / Passed: N / Failed: N / Skipped: N` BLOCK, not the one-line `Failed!  - Failed: 2, Passed: 2608, ...` summary the parser expected. Counts that are zero are simply not printed in the block.
- The gate FAILED CLOSED: unparseable output => exit 2 "could not run", never PASS. That design choice is what made the bug harmless; keep it for every gate script.
- Fix: parse both shapes + `scripts/test_release_gate.py` (8 unit tests pinning both shapes, the last-block-wins rule and SQL-log noise like `Failed executing DbCommand (0ms) [Parameters=[]...]` not being mistaken for a failed test).

## Reusable rules
- Run any new gate/verification script end to end on the real tool before shipping it; reading it proves nothing about the format of the tool's output.
- Gate scripts must have a distinct "could not run" exit code that is not 0.
- Keep `BASELINE_EXCLUDE_TESTS`-style exclusion lists empty: all 5 entries in build-agent.py had silently been fixed already, so the list was only hiding the next regression.
- The release-merge check belongs BEFORE the develop -> main promotion; the build agent's test gate runs on main at deploy time, after the merge already happened.

## Third session (2026-10-15 evening): the sibling-PR dependency went stale, and a red test hid behind it
- Two parallel agents (#418-#422, "fix/tests-group*") landed the same fixes while #415 was open. #415 shrank to the gate + docs + emptied exclude list. The "must merge #412 for green" follow-up two sessions had written down was **already false**: #421 had rewritten the two 4599 tests. A dependency note written into a PR body is a measurement from one commit; re-run the gate on current develop before repeating it.
- The re-run found a different red test that every earlier count had missed because it was masked by the 2 known ones: `HumanViewApiTests.BlockedTask_withOpenDependencyEdge...` (#414 merged it red). Cause: `TryGetProperty("waitingOnTasks", ...)` is true for `"waitingOnTasks": null`, then `EnumerateArray()` throws. The DTO field and the frontend type are nullable, so the test was wrong. Rule for JSON tests: **present is not the same as an array; check `ValueKind == Array`** before enumerating an optional list.
- The gate paid for itself in the very session it was finished: FAIL 2609/2610 (fails alone too, so real) -> fix -> PASS 2610/2610 on the pushed sha. The 843s first run vs 220s second is host load, not a regression; do not treat gate duration as a signal.
- Board 3 transitions: `todo -> review` is refused ("not in the allowed transitions"); hop `todo -> busy`, then the `busy -> review` PUT 422s with gate `comment` until a NEW comment from the agent exists after the busy move. Post the completion comment, hop to busy, post a one-line move comment, then PUT review + implementation_confidence.

- Wrap-up trap (cost a corrective commit): appending to a shared LF log with Python `read_text()` + `write_text()` on Windows rewrites the WHOLE file as CRLF (`write_text` translates `\n` to `\r\n`), so a 1-line append became a 5000-line diff in insights.jsonl / reflection.log.md / events/*.jsonl. Append at byte level (`open(path, 'ab')`, `b'...\n'`) and check `git diff --numstat` shows only additions BEFORE pushing. (grep on this host strips CR in text mode, so `grep -c` cannot be used to look for CRs; use `grep -c -P` with `--binary` or compare numstat.)

## Links
[[taskmanager-develop-red-layered-errors-parse-errors-hide-semantic-same-name-call-silently-dropped-5588]], [[taskmanager-4599-review-exit-gate-two-merged-copies-reduced-to-one-rule-contradicting-tests-pick-the-contract]], [[feedback-reused-worktree-dotnet-test-rebuild-no-incremental-first]].

## Review session (2026-10-15 late): the gate's verdict was only as closed as its parser

Reviewing PR #415 (the gate itself) found three ways the gate could say PASS, or die with the wrong exit code, and proved the good paths on real tool output instead of trusting "fails closed" in the PR text.
- **Verdict built from parsed names, not from the summary count.** `persistent` was the list of parsed `Failed <name> [..]` lines. A summary of `Failed: 5` next to zero parsed names (any logger-format drift) gave `persistent == []` -> PASS. Proven with the PR's own functions on a synthetic summary. Fix: `unattributed = max(0, summary_failed - len(parsed_names))`; any unattributed failure makes the gate FAIL. A gate must reconcile two independent counts, not trust one parser.
- **Exit code of the full run was ignored.** `dotnet test` exiting non-zero while reporting zero failed tests is "cannot trust this run" -> exit 2. Safe to add only after checking a green run exits 0 (it does).
- **Timeout = traceback + exit 1.** `subprocess.run(timeout=)` raises; exit 1 means "real failures" in the gate's own contract. Catch it, return 124, let the missing summary map to exit 2.
- **Probe fail-closed claims with real failing output.** A throwaway xunit project (3 files, packages already in the local NuGet cache) with a passing test, an `Assert.True(false)` test, and `Environment.FailFast` gave: green exit 0, real failure exit 1 with the test name, host crash exit 2. A host crash prints ONLY `Test Run Aborted.` plus stack frames (no `Total tests` block, exit 1), so the summary parser returns None and the gate correctly exits 2. Run the gate itself with `--repo <scratch repo>` that mimics `TaskManager.Api.Tests/TaskManager.Api.Tests.csproj`.
- `dotnet test` has no `--no-incremental` (MSB1001 "Unknown switch"); that flag is `dotnet build` only. In a FRESH worktree plain `dotnet test` builds from scratch anyway.

### Review traps this PR also showed
- **A sibling PR fixed the same test at the source while this one was open.** #415 made `HumanViewApiTests` tolerate `waitingOnTasks: null`; develop's #423 then made the endpoint always send `[]`. After merging develop the hunk was redundant and its comment ("the API sends null") false. Checked with `git merge-tree --write-tree HEAD origin/develop` (clean) and then read what develop changed. Fix: `git checkout origin/develop -- <test file>` after the merge, so the PR no longer carries it.
- **Emptying an exclude list that gates MAIN must be verified on origin/main, not develop.** The build agent gates deploys of main. Ran only the three classes that held the five formerly excluded tests in a throwaway detached worktree of origin/main (10c6c28): all five pass there. It also showed one OTHER red test on main (`WorkflowPolicyEngineApiTests.ConditionsJson_blocksMoveWithMissingField_thenAllowsOnceBothFieldsSet`) that was never on the list; develop already has the fix, so the next promotion clears it, and until then the build agent would refuse to deploy main with or without this PR.
- **JengoWork write-back can lose the response, not the write.** A status PUT returned HTTP 000 (connection dropped) and the retry got 503 while the server restarted; a later GET showed the first PUT had landed (status testing, both scores set). After any dropped PUT, GET before re-sending, and confirm only one copy of the verdict comment exists (the comment POST had returned 200 first and was never re-sent).
- Gate run time on this host: 212s for the full 2610-test suite after a clean rebuild (the 843s first run in the TODO session was host load).

See also: [[taskmanager-4680-quote-validity-completion-pr411-adopted-unpushed-branch-start-process-semicolon-drops-trx-logger]] (same dotnet-test logger family).
