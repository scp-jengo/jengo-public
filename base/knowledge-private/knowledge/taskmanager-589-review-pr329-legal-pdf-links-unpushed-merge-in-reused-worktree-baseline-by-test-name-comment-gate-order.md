---
title: TaskManager 589 review (PR #329, legal PDF links) - GitHub said dirty while the reused worktree held a clean unpushed merge; baseline test failures compared by name; the testing PUT needs a comment first
source: JengoWork task 589 (AI-Werkteam legal documents), REVIEW dispatch, 2026-10-13
type: discovery
date_integrated: 2026-10-13
tags: [review, taskmanager, git, worktree, vitest, score-gate, comment-gate, <github-org>, playwright]
relevance_to_jengo: four small traps that each cost a reviewer a round trip - a PR marked conflicting although the fix already sits unpushed in the task worktree, a "same failures as develop" claim that is only a count, a node_modules junction that can be deleted by a careless worktree removal, and a status PUT that 422s on a missing comment rather than a missing score.
---

# What happened

PR #329 (<github-org>/taskmanager, 8 files) links the two concept PDFs (Algemene Voorwaarden, Verwerkersovereenkomst + AVG-datamap) from the sidebar footer. GitHub reported `mergeable_state: dirty`: develop had gained four PRs (#290/#291/#295/#331) after the branch was last pushed, and #331 touched the same tail of AGENT_PROGRESS.md.

# 1. Look in the task's own worktree before building a merge

The implementer's worktree `C:/projects/taskmanager-589` already held merge commit b43cb4b (develop merged into the branch, made minutes before the "ready for review" comment) that was never pushed. Checks that made it safe to push as-is:

- `git merge-base --is-ancestor <remote head> HEAD` (pure fast-forward of the PR branch)
- `git log HEAD..origin/develop` empty (nothing newer on develop)
- `git diff origin/develop HEAD --stat` equals exactly the PR's file list (no stowaways from the merge)
- `git diff origin/develop...HEAD -- AGENT_PROGRESS.md` is `+` lines only

Then push, wait ~10 s for `mergeable_state: clean`, merge. Look first (`git status -sb`, `git log origin/<branch>..HEAD`) - redoing the merge by hand would have produced the same tree and risked an AGENT_PROGRESS.md seam error.

# 2. "The same failures as develop" is verified by test name, not count

The PR claimed the 33 AppSidebar.test.tsx failures also fail on develop. Verified with `vitest run --reporter=json --outputFile=...` on both trees and a set comparison of `fullName -> status`: no test fails on the PR that passes on develop, no reverse, 3 new tests, all passing. Full suite: 34 failures = 33 AppSidebar + 1 TaskDetailPanel Auto-fill, again identical on develop.

Baseline tree: `git worktree add --detach C:/temp/<x> origin/develop`, then `cmd //c "mklink /J node_modules <real>\\node_modules"`. **Remove the junction first with `cmd //c "rmdir node_modules"` before `git worktree remove --force`** - rmdir on a junction removes only the link; checked afterwards that the shared node_modules (371 entries) was intact.

# 3. The status PUT to testing can 422 on `missing: ["comment"]`

PUT `{"review_confidence":74,"test_confidence":76,"status":"testing"}` returned 422 `{"gate":..., "missing":["comment"]}` - not a score problem. The comment gate wants a fresh comment on the task before the move. Order that works: post the single verdict comment (it doubles as the score rationale), then ONE PUT with both scores and the status. Read the response: status `testing` and both scores echoed.

# 4. Reviewing an <github-org> repo on this host (2026-10-13)

- Every `gh auth` keyring token was invalid (401). vault entry works; extract it into a file without printing (see vault-api-credential-command-prints-secret-in-clear), set `GH_TOKEN`, confirm `gh api user --jq .login` = <github-org>.
- Push without gh: `git -c "http.extraheader=Authorization: Basic $(printf 'x-access-token:%s' "$T" | base64 -w0)" push origin <branch>`.
- Merge and branch delete over REST: `PUT /repos/<o>/<r>/pulls/<N>/merge` with `merge_method`, `sha` pin, commit_title and message (include the Jengo-Task / Jengo-Run trailers), then `DELETE /git/refs/heads/<branch>` after checking no open PR uses it as base.

# Browser check recipe (TaskManager, Development)

`appsettings.Development.json` has `Auth:DevUser`, but the sign-in is not automatic: open `/api/auth/login?returnUrl=/` once in the Playwright context, then the SPA loads as that user. Scratch instance: `dotnet build -o <tmp>`, `ASPNETCORE_ENVIRONMENT=Development`, `ASPNETCORE_URLS=http://<ip-address>:<port>`, `ConnectionStrings__Default=Data Source=<tmp>.db`, working directory = the TaskManager.Api folder (wwwroot comes from there). Start it with `Start-Process -PassThru` so the PID is known and kill only that PID. Headless Chromium does not render a PDF in the new tab (popup url stays empty), so assert on the navigation response (`/legal/*.pdf` -> 200 application/pdf) and on byte-identity through `ctx.request.get`, not on the popup page.

# Review verdict

Approved and merged (squash 05dd0cf). Open for the owner: whether "the application" meant the TaskManager sidebar, public static concept PDFs after the next release, refresh + drop the "concept" labels after sign-off.

Related: [[jengowork-score-gate-review-confidence-required-for-testing-lane-transition-1616]], [[gh-auth-stale-keyring-token-recover-via-existing-worktree-remote-url-695]], [[a client-platform-frontend-worktree-missing-node-modules-junction-fix]].
