---
title: Reconciling two diverged repos - a cherry-pick port does not reconcile them; record ancestry with a no-op merge proved by tree equality, then fast-forward the other side; and the .NET SDK's free commit stamp makes a manual deploy traceable
source: JengoWork task 4291 (TODO dispatch), <github-org>/jengomail PR #55 (merged ea2e537) + PR #64, verified 2026-09-30
type: pattern
date_integrated: 2026-09-30
tags: [jengomail, git, repo-reconciliation, ancestry-merge, deploy-traceability, dotnet-sdk, mirror]
relevance_to_jengo: any time two repos share a product (agent repo vs owner repo) and a "port the missing commits" PR is treated as the end of the job; also every manual-deploy service (no CI) where nobody can say which commit is live
---

# 1. A cherry-pick port leaves the repos diverged in git's eyes

Task 4291 asked to reconcile `owner/jengomail` (2 commits the trunk lacked) with the trunk `<github-org>/jengomail` (28 commits the other lacked). A prior session opened PR #55 that cherry-picked the two commits. The content was right, but the cherry-picks have new SHAs, so `git rev-list --left-right --count trunk/develop...other/develop` still said "34 / 3" and the other repo could never be fast-forwarded. The port fixed the *code*, not the *topology*.

Recipe that closes it (no force-push, both histories intact):

1. Merge the trunk develop into the PR branch first (`git merge origin/develop`, never rebase).
2. `git merge other/develop --no-commit --no-ff`. Expect conflicts in exactly the files you cherry-picked.
3. Resolve each hunk to "ours" **only after reading it** - here ours was a superset in DraftEditor (Paperclip icon + i18n title vs their emoji), and in McpOAuthEndpoints their block re-declared `var me` that the CSRF hardening had already moved earlier, so taking theirs would not compile. Blindly `-X ours` or `--ours` would also discard any auto-merged non-conflicting hunk of theirs.
4. **Prove the merge is a content no-op**: `git write-tree` must equal `git rev-parse HEAD^{tree}` (both printed `33676265...`). Equal trees prove the ports cover every content difference; unequal trees mean a real change was missed or altered.
5. Commit. Now `merge-base --is-ancestor other/develop HEAD` is true and the counts read "N / 0".
6. **Merge the PR with a merge commit** (`gh pr merge --merge --match-head-commit <sha>`). Squash or rebase drops the ancestry commit and re-creates the divergence. Put this in the PR body in bold; a generic reviewer will otherwise squash.
7. After the merge, fast-forward the other repo: `git push <other> <sha>:refs/heads/develop` (dry-run first; the output must be `a..b`, never `+a...b`).

Decision recorded: the other repo was labelled a **read-only mirror** (GitHub description, plus a README section on the trunk) rather than archived. Archiving makes pushes from the owner's laptop fail silently-until-tried; that is the owner's call once the laptop's `origin` is repointed.

# 2. The .NET SDK already stamps the commit - deploy traceability is nearly free

`dotnet build/publish` from a git checkout (SDK 8+, here 10.0.300) appends `+<full sha>` to `AssemblyInformationalVersion`; `Get-Item x.dll | % VersionInfo | % ProductVersion` -> `1.0.0+0d2c795...`. No build step needed. What was missing was the readout and a guard:

- `GET /api/version` (anonymous, `Cache-Control: no-store`) returns `{version, commit, shortCommit}`. A build without `.git` returns `commit: null` - honest, not invented. Anonymous is required because `deploy.py` has no session; controllers still 401.
- `deploy.py` refuses a dirty tree and a binary whose commit is not an ancestor of trunk develop (it reads the sha out of the *published DLL*, so `--skip-build` is covered), and after the health check requires `/api/version` to equal the sha it built (exit 2 otherwise). `--allow-off-trunk` overrides with a logged warning.
- Caveat: the stamp is HEAD's sha, so a dirty tree is invisible in the DLL - that is why the dirty check is a separate guard.
- Why it mattered: production had received 26 never-pushed laptop commits because `dotnet publish` ships the working tree, and nobody could say which commit was live. Bundle-hash fingerprinting could not answer it either, because the frontend lockfile is stale (`lucide-react` missing, task 4673), so `npm install` resolves different versions than the deployer's.

Test the deploy helpers without ever deploying: import `deploy.py` with a stubbed `jengo_vault` module, point `PUBLISH_DIR` at a Debug build, create an unreachable commit with `git commit-tree HEAD^{tree} -p HEAD -m x` to exercise the off-trunk refusal, and serve `/api/version` from a local `http.server` for the match/mismatch/old-build cases. Then boot the real DLL on a spare port and run the verifier against it; kill only that PID.

# 3. Smaller lessons

- **Noticed-but-not-filed rots.** An earlier session's progress note already said "`npm ci` fails on develop (lockfile missing lucide-react) - pre-existing, untouched" and never filed it. Filing it (4673) is the only way it gets fixed.
- **Requesting an approval-gated vault credential pings the owner immediately**, even with `--meta` in a headless session (`vault credential` -> request #242, owner notified). Do it once, with a real reason, only when the result unblocks the task; never to "peek".
- **Wrong-account env token = silent 404.** `GH_TOKEN` in the environment was another account (<ambient-account>): `gh api repos/<github-org>/jengomail` returned 404, not a permission error.
- **JengoWork lane path is written down three times and still rediscovered**: `todo -> review` returns HTTP 403 (not an allowed transition); the working route is `todo -> busy`, then post a comment *after* entering busy (else 422 `{"gate":"comment","missing":["comment"]}`), then `review` with the score. See [[taskmanager-4029-sprint-entity-already-on-develop-todo-review-needs-busy-plus-comment]] and [[jengowork-epic-todo-dispatch-drive-children-unblock-comment-before-move-gate-3629]]. Notes nobody reads do not fix a repeating failure; the real fix belongs in `BuildTodoTaskPrompt` (jengo-agi), which was deliberately not touched here because a jengo-agi merge self-deploys (hard rule 6).

Related: [[jengomail-two-diverged-repos-owner-vs-<github-org>-rescue-pr2-merged-4184]], [[jengomail-testing-failed-after-merge-no-autodeploy-diagnostic-3226]], [[git-fetch-two-refs-fetch-head-is-first-ref-false-no-overlap-3333]].
