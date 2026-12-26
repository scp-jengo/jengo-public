---
title: Schedule-handler re-run on an "already fixed" duplicate - the fixed claim went stale in under a day, `dotnet test` has no --no-incremental, and an until-grep Monitor fires on the previous run's log
source: JengoWork task 6197 (TaskManager board 3, <github-org>/taskmanager), schedule handler dispatch 2026-10-22
type: discovery
date_integrated: 2026-10-22
tags: [taskmanager, board3, schedule-handler, duplicate-ticket, stale-verification, dotnet-test, monitor, stale-log]
relevance_to_jengo: every board 3 schedule/prioritize handler re-run on a ticket whose fix is "already merged" repeats the verification; two tool traps cost a wrong first result and a false "finished" event.
---

# Re-verify a "duplicate, already fixed" claim on every handler re-run

## Core Claims

1. **A "24 passed, 0 failed" verification is a snapshot, not a state.** Task 6197 (11 red SprintLifecycleApiTests) was fixed by PR #640 (task 6144, done, v788). The first schedule pass (develop 7d996ba5) recorded 24/24 and asked the owner to close the ticket as a duplicate. the owner re-ran the handler the next morning. On develop 80d7e10b the same class was 22/24: PR #680 (task 5731, removes the `busy` lane from the default board template) landed in between, and two of the originally listed tests (`End_byFullAccessAgent_...`, `End_byHuman_sameBoardConfig_...`) call `LaneAsync(board, "busy")` and now throw "Sequence contains no matching element". Different cause from the ticket, same two test names. Ownership: open draft PR #691 (5731 follow-up) plans to repair them but its diff did not touch the test file yet.
2. **So on a re-run: fetch origin, build, run the class again, and correct the earlier comment explicitly** ("updates comment N: its 24/24 is no longer true"). The recommendation (close as obsolete, fix lives elsewhere) stayed the same; the evidence did not.
3. **`dotnet test` rejects `--no-incremental`** (MSBUILD error MSB1001 Unknown switch, exit 1, no tests run). The recipe is `dotnet build <proj> --no-incremental` and then `dotnet test <proj> --no-build --filter ...`. This is the form `feedback-reused-worktree-dotnet-test-rebuild-no-incremental-first` means; the one-liner `dotnet test --no-incremental` does not exist.
4. **A background job chained with `;` or `echo EXIT=$?` reports "completed (exit code 0)" even when the test run failed** (the echo is the last command). Read the log, not the notification's exit code.
5. **An `until grep -q "EXIT=" log` Monitor on a reused log path fires immediately on the PREVIOUS run's file.** The first Monitor event here showed the old MSB1001 text and "EXIT=1" seconds after launch, before the new build had started writing. Same class as the stale-/tmp warnings: stamp the log with a per-run suffix (`_run2`), or `rm` it before launching, and add a negative guard (`! grep -q MSB1001`) or compare mtime to launch time.
6. **The handler-outcome endpoint answered 404 for a `dispatch-<task>-<guid>` correlation id too**, not only for `run-...` ids. The contract id format is not the difference; the fallback stays a comment (no move, no scores). See [[jengowork-handler-session-no-correlation-id-cannot-report-outcome-5958]].

## Routing used

Schedule handler cannot close a ticket (`obsolete` is a human-only lane). When the work is finished elsewhere and the residual belongs to a different in-flight PR, scheduling someday/soon/now only sends an executor to finished work. Ask for the human close with `**What I need from you:**` first, put the residual owner (PR + task link) in the body, and emit `HUMAN_ONLY:` in the final stdout.

## Related

- [[feedback-reused-worktree-dotnet-test-rebuild-no-incremental-first]] (memory): stale bin/obj gives false failures.
- 6144 / PR #640: the original 11-test fix. 5731 / PR #680, #691: the busy-lane removal and its follow-up.
