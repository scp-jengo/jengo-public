---
title: "Merged stale branch: X" PR with 0 changed files - 5-check redundancy proof and close-out refinement
source: JengoWork task 6175 (jengo-agi, PR #311), sibling of 6161-6167, 6172, 6176-6185
type: pattern
date_integrated: 2026-10-20
tags: [stale-branch-merge, empty-remerge, clickup-refinement, jengo-agi, git, patch-id]
relevance_to_jengo: turns the recurring "stale-branch PR is already shipped" dispatch into a fixed 5-minute check plus a standard close-out spec
---

## Signature

Task title `Merged stale branch: <branch>`, PR head is `<branch>-merged`, description says "merge completed
cleanly with zero conflicts". Many of these are empty: the branch's work already landed on develop under
another PR (6175: branch commit 5305790 at 20:39, the same patch merged as PR #171 six minutes later), so the
tool's develop-into-branch merge nets to nothing and PR #311 shows `changedFiles: 0`.

## 5 checks that prove it (all read-only, none trusts the task text)

1. `gh pr view N --json changedFiles,state` -> 0 and OPEN.
2. `git diff --stat origin/develop...origin/<branch>-merged` (THREE dots) -> empty. The 2-dot diff is useless:
   it shows everything develop gained since (6 files / 907 lines of unrelated drift on 6175).
3. `git show <branchCommit> | git patch-id --stable` equals `git show <developCommit> | git patch-id --stable`
   (same id 451481f6d86a on 6175) - proves the shipped change is the same change, not a lookalike.
4. The shipping PR is MERGED and `git merge-base --is-ancestor <mergeCommit> origin/develop` exits 0.
5. The deployed artifact is real: `C:\deployed\jengo-agi\runtimes\win-x64\native\e_sqlite3.dll` exists after
   many self-deploys since the fix (a fix can be in git and never deployed; this one is live).

<github-org> is not the ambient gh account: `printf 'protocol=https\nhost=github.com\nusername=<github-org>\n\n' |
git credential fill` yields the token; pass it as `GH_TOKEN` for the single `gh` call.

## Two traps that cost a detour

- The merge-notes narrative can name the WRONG file. 6175 said `SelfDeployService.cs`; the commit touched
  only `scripts/self-deploy-helper.ps1`. Take the file list from `git show --stat`, never from the prose.
- `git grep -n ... origin/develop | head -30` truncates in byte order, uppercase paths first, so a lowercase
  `scripts/...` hit is cut off and looks like "develop has no fix". Grep the one suspect file directly.

## Standard outcome

Refine (do not close from backlog; agents cannot set done/closed anyway) as a close-out spec: title
`Close empty PR #N: <what> already shipped in PR #M`, 6-section description with the checks above as How to
test, scores about value 3 / effort 1 / urgency 2 / risk 2, intent_confidence about 80. Pre-seeded scores
(8/3/8 on 6175) priced the fix itself; override them and say so in the one comment. Post the comment BEFORE
the status PUT (JengoWork gate), then PUT `refined` and read `err`/`gate` off the response. The review lane
then closes the PR unmerged and links the shipping PR.

Related: [[branch-reconciliation-ahead-count-nonzero-yet-zero-loss-manual-merge-and-patchid-4695]] (same
patch-id proof for the branch-reconciliation tool).
