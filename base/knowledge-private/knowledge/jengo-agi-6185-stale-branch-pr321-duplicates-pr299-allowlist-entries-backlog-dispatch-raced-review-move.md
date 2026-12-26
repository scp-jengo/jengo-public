# jengo-agi 6185: stale-branch PR #321 duplicates allowlist entries PR #299 landed 28 seconds after the task was created; BACKLOG dispatch raced the move to review

Task 6185 (JengoWork board 1, "Merged stale branch: fix/3073-remove-clickup-worker"), 2026-10-20. Dispatched as BACKLOG refinement; the live-status guard fired before any write.

## What was found
- PR <github-org>/jengo-agi#321 (head `fix/3073-remove-clickup-worker-merged`, 7d29313, base develop) is OPEN, `mergeStateStatus` DIRTY / `CONFLICTING`. Against the merge-base it adds 4 lines to `.secretscan-ignore` (three fake-token test fixtures: ManagementConsoleTests.cs, TestPipelineServiceTests.cs, TestSuiteRunnerTests.cs).
- develop (b8bc256) already carries exactly those three entries, landed by PR #299 (merged 2026-10-20T19:42:04Z, the task 6163 allowlist). The task itself was created at 19:41:37Z, so the resolver cut its branch just before #299 merged. `git diff origin/develop <pr head>` is 1 file, +1/-2: only the comment wording of three lines differs.
- The three files the merge notes call "conflict files" (CyclingResolverService.cs, OrchestrationService.cs, wwwroot/index.html) are byte-identical between the PR head and develop. The feature (remove the ClickUp worker poll loop, drop the Boards tab, redirect a stale `activeCfgTab === 'boards'` to settings) shipped as PR #181 (merged 2026-09-10, ancestor of develop). The first attempt, PR #179, was closed. In `wwwroot/index.html` the only remaining `clickupOn` mention is a comment explaining its removal.
- The right resolution is "close PR #321 unmerged, link #181 and #299". A merge would only conflict on comment lines.

## The race
The first GET showed `backlog`; the re-GET immediately before the description PUT showed `review` (the stale-branch pipeline moves the task itself, `date_updated` 19:42:31Z). Per the LIVE-STATUS GUARD nothing was written (description, scores and status all untouched; scores on the task stay at the pipeline's 21/8/8/IC95, which size the original feature, not a close-out). Draft close-out spec (title, Problem/Solution/Done-when, V3/E1/U2/R2, IC78) was prepared and discarded.

## Reuse
- Same class as [[jengo-agi-6162-stale-branch-pr298-allowlist-only-feature-shipped-pr287-backlog-dispatch-raced-review-move]] and [[jengo-agi-6172-stale-branch-pr308-empty-remerge-shipped-as-pr256-backlog-dispatch-raced-review-move]]. A REVIEW dispatch on 6185 should close #321 (feedback, because the testing lane refuses without completion evidence).
- Always re-GET status right before the description PUT (build the body first into a variable, then `status check && printf | curl`); here it saved a destructive write on a task that had already advanced.
- Git Bash trap: `git show origin/develop:.secretscan-ignore` fails with `ambiguous argument 'origin\develop;.secretscan-ignore'` because MSYS reads `ref:.dotfile` as a POSIX path list and rewrites `:` to `;`. `git show origin/develop:Services/X.cs` was fine. `export MSYS2_ARG_CONV_EXCL='*'` fixed it for the whole call.
- <ci-account> `gh` token: `printf 'protocol=https\nhost=github.com\npath=<github-org>/jengo-agi\n\n' | git credential fill` then `GH_TOKEN=... gh ...`; the stored gh logins are invalid.
