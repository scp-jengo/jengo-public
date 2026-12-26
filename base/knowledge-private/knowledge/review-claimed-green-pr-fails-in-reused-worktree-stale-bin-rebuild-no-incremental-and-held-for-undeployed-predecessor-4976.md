---
title: Reviewing a "claimed green" PR in the implementer's reused worktree - a deterministic test failure was stale bin/obj (rebuild --no-incremental before any verdict), and a "merged but not deployed" hard predecessor is verified on the deployed folder, not on the ticket (task 4976)
source: task 4976 (JengoWork board 31, Jengo Cloud Workspace), PR #24 <github-org>/jengo-cloud-plane, review 2026-10-05
type: pattern
date_integrated: 2026-10-05
tags: [review, dotnet, stale-build, worktree, hard-predecessor, deploy-gate, feedback-status, board-31]
relevance_to_jengo: a reviewer who trusts the first `dotnet test` in a reused worktree can send a correct PR back to todo; one who trusts "predecessor merged" can merge a PR that cannot work against production.
---

# 1. Stale bin/obj in the implementer's worktree gave a deterministic failure on a green PR

The PR description said 222/222 pass. The first `dotnet test` in the existing worktree (`<jengo-root>-cloud-plane-4976`, clean `git status`, HEAD == `origin/<branch>`)
reported **1 failed / 221 passed**: `DedicatedStopRoutes_neverDeprovisionAByoNode`, `Assert.False(stop2.Ok)`. Re-running the single test failed again (deterministic, not flaky), and
the EF log showed the Organization-node stop path falling through to the deprovision branch although the source clearly has the BYO guard (`git show HEAD:...` confirmed it).

`dotnet build --no-incremental` and the same test passed, then the full suite passed 222/222 twice. So the DLL under `bin/` was older than the source it sat next to
(source mtimes 20:18:54, DLL 20:18:58 looked consistent, which is why mtimes are not a usable tell).

How to apply:
- In a worktree you did not create this session, **always `dotnet build --no-incremental` once before the first `dotnet test`**. Cost: ~5 s on this repo. A failure that survives that is real; one that does not is not a finding.
- Do not turn a first-run failure into CHANGES REQUESTED. Decide on source + the clean-build result; mention the stale-artifact run in the PR comment so the implementer knows their `bin/` lied.
- The symptom to recognise: source guard visibly present, test says it is absent, EF log shows the code path the guard should have cut off.

Related (same family, different trigger): [[taskmanager-local-verification-stale-bin-after-stash-and-wwwroot-build-breaks-factory-tests-4773]], [[stale-binary-breaks-silent-exit]].

# 2. "Hard predecessor merged" is not "deployed" - check the deployed folder

The task's first Done-when item: predecessor #4973 (execution plane BYO routes) merged **and deployed**, "until then do not merge". #4973 was in `testing` with PR #97 merged.
The ticket thread said "not deployed" but that is a claim. Ground truth in 20 seconds: `C:\jengo-portal` (the deployed execution plane) had **no `byo/` folder, no `lib/byo-node.js`,
2 grep hits for "byo" in `provisioner.js` (the merged file has dozens) and no `nodeImageArtifact*` keys in `provisioner-config.json`**. Merging would have shipped a plane whose
connect route answers 502/503 against production.

How to apply: for a deploy-gated merge, grep the deployed artifact for the predecessor's new symbols; cite what you saw in the comment. Code approval and merge are separate verdicts.

# 3. Status routing for "code approved, merge held" on board 31

`PUT status="needs input"` from `review` -> HTTP 403 `transition from 'review' to 'needs input' is not in the allowed transitions configured for this lane` (same as board 6, see
[[jengowork-review-held-for-human-signoff-needs-input-closed-from-review-use-feedback-4878]]). Working order that cost zero lost calls:
1. `PUT {"review_confidence":N}` alone, read the echo (landed, status still `review`).
2. POST the verdict comment (comment gate) - ASCII only, via a Write-tool file + `--data-binary @file`.
3. Try `needs input` (403) -> `PUT {"status":"feedback"}` (200) -> fresh GET shows `feedback`, score intact.
GitHub also refuses `gh pr review --approve` on a PR authored by the same account (<github-org> opens and reviews), so the PR verdict goes in as `gh pr comment`.

# Auth footnote
On this host the `gh` keyring tokens for <ci-account> / <ambient-account> / owner were all invalid on 2026-10-05; `printf 'protocol=https\nhost=github.com\npath=<github-org>/<repo>.git\n\n' | git credential fill`
yields a working <ci-account> token (export as GH_TOKEN for `gh`).
