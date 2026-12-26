# TaskManager develop red (task 5588): a ticket's error list is a lower bound - peel the layers in a throwaway worktree

**Task:** 5588 (BACKLOG refinement, 2026-10-15). Ticket said "5 backend errors, 2 tsc errors, 21 tests". Real surface on develop 5d1f456: 3 compile fixes, 6 tsc errors, 37 red API tests (7 classes), 21 red vitest tests, plus a gate-contract conflict nobody had listed.

## Pattern 1 - parse errors hide everything after them (C# and TS both)
- `dotnet build` stops at syntax errors (CS1001/CS1002/CS1003) before it ever reports semantic ones (CS0128 duplicate local). `tsc -b` does the same: a stray `>>>>>>> origin/develop` (TS1185) produced ONE error and hid the other five.
- So a ticket that lists "N errors" lists only the first layer. A second misplaced record close (`Epic_id = null);` from #336) appeared only after fixing the first one (`TaskTypes.Auto);` from #367).
- Method: create a detached worktree off `origin/develop`, apply the minimal scratch fix for each layer, rebuild, repeat until clean. Count the REAL red surface (build, tsc, dotnet test, vitest) before sizing the task. Delete the worktree afterwards; nothing from it is committed.

## Pattern 2 - a semantic merge can drop behaviour without any compile error
- #373 (d67d724) added `CheckReviewExitMergedVersionAsync` at four call sites; #367 (423ac05) then replaced two of them in WorkItemsController with `CheckReviewExitAsync` under the SAME variable name `reviewExitViolation`. No CS0128 there, so it compiled - but the native move path lost the "version must be recorded" gate and MergedVersionReviewGateApiTests went red (expected 422, got 200). In TasksController / ClickUpV2Controller both calls survived, which is exactly where the duplicate-local compile error surfaced.
- Detect with a pickaxe per file: `git log -S'<MethodName>' -- <controller>` and `git show <merge> -- <controller> | grep <MethodName>`; a method that exists in the service and tests but is missing from one controller is the tell.

## Pattern 3 - two PRs encoding conflicting contracts for the same task
- #367 `CheckReviewExitAsync`: PR closed without merging does NOT hold the task; GitHub unreachable fails open. #373 `CheckReviewExitMergedVersionAsync`: a linked PR with no recorded version is refused (the owner 2026-10-14, "cannot resolve = refused"). Restoring #373 everywhere flips `LinkedPrClosedWithoutMerging_doesNotHoldTheTask` red. Verified empirically (scratch restore + run the three gate test classes: 65 pass, 2 fail).
- Not a compile problem, so it needs a decision (A keep both and teach #373 to ignore closed-unmerged PRs, B only #373, C only #367). Default A posted on the task, non-blocking.
- ConfidenceAutomationService (agent auto-advance cascade) is a fifth call site that only runs #373's gate; AgentReviewConfidenceWrite_withAnOpenPr expects #367's `review_exit` reason there.

## Frontend facts worth keeping
- TaskFilterBar.tsx:233 `saved.current?.handling` was never declared (since #203, 0352111; the real ref is savedPrefRef, applied later via setHandling), so 6 tests throw ReferenceError. `laneCounts` prop became unused in f07a07c (TS6133).
- HumanAttentionView: `updatedUtc` typed string|null; `timeAgo(null)` -> RangeError in Intl.RelativeTimeFormat (task 5547 fallback tests expect "no age"); other failures: `api.boards is not a function` (mock drift) and a mojibake arrow in the test (cp1252 again, see taskmanager-develop-semantic-merge-breaks-stray-marker-test-file-cp1252-repair-pr-retarget-merge-5441.md).

## Reuse
Before sizing any "develop is red" ticket: peel layers in a throwaway worktree, list red tests per class, pickaxe the suspicious calls, and run the contested tests with the "obvious" fix applied to find out whether the fix is decision-free or exposes a contract conflict.
