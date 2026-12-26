# "Merged stale branch" task whose PR is a one-blank-line diff: refine it as "close the PR unmerged" (task 6166, 2026-10-20)

## Trigger
JengoWork task 6166 "Merged stale branch: feature/4146-ssh-machine-onboarding" (board 1, jengo-agi) was dispatched to a BACKLOG refinement session ~2 min after the resolver created it. Unlike 6161/6162/6163/6164, the task was still `backlog` at every re-check, so the full refinement could be written and moved to `refined`.

## What was true (all verified through the GitHub API, no clone needed)
- PR `<github-org>/jengo-agi#301` (head `feature/4146-ssh-machine-onboarding-merged`, base develop, OPEN, MERGEABLE): `changedFiles 1`, `+0/-1`, the only change is a deleted blank line in `AGENT_PROGRESS.md`. `compare/develop...<head>` says `ahead_by 8, behind_by 0, files [AGENT_PROGRESS.md]`.
- Why "ahead 8" with no code: the feature shipped as PR #236 (merged 2026-10-17) with a **squash** merge, so the old branch's 8 commits are not ancestors of develop even though their content is. The branch scanner sees unmerged commits; the tree says nothing is left.
- #236's merge commit `41b5c4f8` is an ancestor of develop (`compare/develop...<mergeCommit>` -> `behind`, `ahead_by 0`). On develop: `Program.cs` (ssh-onboard route), `Services/NodeRegistryService.cs` (OnboardViaSshAsync), `JengoAGI.csproj` (SSH.NET reference) and `tools/JengoAGI.Tests/NodeRegistryServiceSshOnboardingTests.cs` all exist (`gh api repos/<r>/contents/<path>?ref=develop`).
- The original branch `feature/4146-ssh-machine-onboarding` is already deleted; only the `-merged` branch remains.
- The task's "Merge notes" describe a conflict resolution in AGENT_PROGRESS.md, which reads like a feature merge; the net effect of that resolution is the removed blank line.

## What the refinement wrote
Title rewritten to "Close stale-branch PR #301 for SSH machine onboarding (already shipped in PR #236)". Spec: Problem (re-merge with no code, merging would record a false merge), Solution (close unmerged with a pointer to #236), Done when (re-check `gh pr diff 301 --name-only` right before closing; if any other file appears do NOT close; PR CLOSED not merged; develop still has the feature), machine-checkable How to test (`gh pr view 301 --json state,mergedAt`). Scores V3/E1/U2/R2, intent_confidence 72 (the ticket title implies "merge it"; "close" is my call, both are harmless and closing is reversible).

## Auth on this host (supersedes the `git credential fill` recipe in the 6162 doc)
The vault CLI (`jengo-system-private/tools/vault-api.py`, see vault for the CI credential) returns the CI token. The command prints a `[*] Fetching...` / `[+] Credential Details:` preamble before the JSON, so parse from the first `{` (`json.JSONDecoder().raw_decode(text[text.index('{'):])`), not `json.loads` of the whole output. Pass it as `GH_TOKEN` for the one command; `gh pr view/diff/list`, `gh api compare/contents` all work. Never print or store it.

## Reuse
- Same first moves as [[stale-branch-merged-pr-net-diff-secretscan-allowlist-only-feature-shipped-earlier-backlog-dispatch-races-review-6162]]: compare head to develop, check the feature paths on develop, then judge. Add: look up the feature's own earlier PR (`gh pr list --search "<task id>" --state all`) and confirm the merge commit is an ancestor of develop; squash merges explain a branch that looks unmerged but has zero net diff.
- Race handling: re-GET the status immediately before each write (description PUT, comment, status PUT). When the dispatch is still `backlog` within a few minutes of creation, do the spec first and verify extras afterwards; the sibling sessions that investigated ~10 min before writing lost the race.
- Spec rule for this ticket class when the residue is a no-op or trivially reversible: write it as "close/park the PR", not a feature spec, and name the guard condition ("if any other file shows up, review instead of closing").
- Suggestion, not done here: the resolver already moves its own tasks to review within minutes, so BACKLOG dispatches for resolver-created tasks mostly burn a session on the guard. A dispatch-side skip for `Merged stale branch:` titles would save that.
