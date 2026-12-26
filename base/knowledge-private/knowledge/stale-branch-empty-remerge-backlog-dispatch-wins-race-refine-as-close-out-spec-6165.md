# "Merged stale branch" task with an EMPTY PR: when the BACKLOG dispatch wins the race, refine it as a close-out spec (task 6165, 2026-10-20)

## Trigger
JengoWork task 6165 "Merged stale branch: feat/4766-orchestrator-auto-moves" (board 1, jengo-agi, PR #302, head `feat/4766-orchestrator-auto-moves-merged`). Dispatched as BACKLOG refinement. Unlike its same-day siblings 6161-6164 (the pipeline moved them to `review` before the dispatch could write, so the live-status guard exited silently), this one stayed `backlog` with 0 comments and no scores for the whole ~20 minute session, so the refinement had to produce something real.

## Evidence recipe (all machine checks, about 5 minutes)
- `gh pr view 302 --repo <github-org>/jengo-agi --json changedFiles,additions,deletions,mergeCommit` -> 0 / 0 / 0 / null. Needs the <ci-account> token (`git credential fill`), the ambient <ambient-account> token cannot resolve the repo.
- `git fetch origin develop <head-branch>`, then compare `git rev-parse origin/develop^{tree}` with `git rev-parse <headRefOid>^{tree}`: identical (`05a359a0`). The task text "merge with develop was clean, 211 files of new functionality included" describes how the merge was done; the net change is nothing. An ort merge with an identical result tree means every hunk of the stale branch is already on develop (a hunk develop changed differently would have conflicted or shown up in the diff).
- Feature shipped: `git log origin/develop -i --grep=4766` -> `94516c7 ... (#273)` on 2026-10-14, 5 files, +484 (Program.cs, AgentCoordinator.cs, JengoWorkMonitor.cs, OrchestrationService.cs, a 285-line test file), ancestor of develop. The merge notes in the ticket named exactly those four files.
- Tests on a fresh shallow clone of develop: `dotnet test tools/JengoAGI.Tests/JengoAGI.Tests.csproj --filter "FullyQualifiedName~OrchestratorAutoMoves"` -> 10/10. Pass the `.csproj` path explicitly.

## Handling chosen
Rewrote the task as a close-out spec instead of a review spec: title "Close empty PR #302: ... already shipped in PR #273", Problem / Solution / Done when / How to test / How to review / Technical notes (1735 chars, ASCII only), scores V3 E1 U2 risk 5 intent_confidence 75 in ONE PUT, one TL;DR comment with the score rationale and the two open uncertainties, then an explicit status PUT to `refined`. I did not close the PR or touch any branch (refinement scope).

Gotchas hit again:
- The PUT with description + value/effort/urgency/risk/intent_confidence returned status `backlog`: auto-advance did NOT fire (same as 3054). The explicit `{"status":"refined"}` PUT worked, no gate.
- Re-GET the live status before each of the three writes (PUT, comment, status); the siblings lost this race, 6165 did not, and nothing in the first minutes tells you which case you are in.
- Nothing in jengo-agi or jengo-system-private matches the title prefix "Merged stale branch", so renaming the task is safe.

## Open caveat for the executing session
Precedent is mixed on who closes an empty `-merged` PR. The 6152 REVIEW session (jengomail) closed it, and then `PUT testing` was refused by gate `completion_evidence` (a closed PR is not a merged PR, an attached evidence file did not clear it) and `feedback` needed a `**What I need from you:**` comment first. 6153 left the PR open for a human. If the todo/review session on 6165 closes #302 and its status move is refused, fall back to `feedback` with the ask comment, do not retry-loop.

## Root cause worth fixing (hypothesis, not verified)
At least ten tasks of this shape appeared on 2026-10-20 (6152-6156 jengomail, 6161-6165 jengo-agi); the PR is empty on 6152, 6153, 6155, 6161 and 6165, and a 3-5 line secret-scan allowlist on 6162 and 6163. Each time the feature had already shipped under another PR, usually a squash merge. A squash makes the original branch's commits non-ancestors of develop, so a "stale branch" scan flags the branch, merges develop forward, opens a `-merged` PR and a task, and a human or agent then spends a cycle proving it is empty. A cheap guard before opening the PR: skip (or auto-close with a comment linking the shipping PR) when the merged head's tree hash equals `origin/develop`'s tree, or `changedFiles == 0`. The producing code was not found in jengo-agi (develop), jengo-system-private or the local taskmanager checkout, so this is a pointer for whoever owns the resolver. Same ancestry blind spot as `branch-reconciliation-scan-false-positive-squash-merge-3172.md` and `taskmanager-branch-reconciliation-squash-merge-ancestry-false-negative-3405.md`.

## Reuse
- Won-race "Merged stale branch" refinement with an empty PR: run the four checks above, write the close-out spec, one PUT, one comment, explicit status PUT, re-GET to confirm scores non-null and no `??` in the description.
- Lost-race case and the secret-scan-allowlist variant: `stale-branch-merged-pr-net-diff-secretscan-allowlist-only-feature-shipped-earlier-backlog-dispatch-races-review-6162.md`. REVIEW-lane variants: `jengomail-merged-stale-branch-pr-empty-fix-already-shipped-board37-review-to-feedback-6153.md`, `review-dispatch-pr-body-claims-full-feature-net-diff-is-duplicate-of-merged-work-6058.md`.
