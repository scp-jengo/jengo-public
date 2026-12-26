---
title: Judging a project-scoped skill-table-row experiment - scan the project's sessions, and expect the row to reach only some of them
source: JengoWork task 5863 (experiment-gate verdict for 2026-09-24-passwordmanager-skill-row-develop-trunk), 2026-10-19
type: pattern
date_integrated: 2026-10-19
tags: [experiment-gate, verdict, clickup-refinement, passwordmanager, transcripts, repo-table, origin-develop]
relevance_to_jengo: every correction to a repo row in clickup-refinement.md becomes an experiment-gate task five sessions later. The row is a long cell on a ~900-line skill, and the transcripts show it is read by fewer sessions than the commit message assumes. Knowing that tells you where else the same fact has to live.
---

# Verdict for the Password Manager repo row (develop is the PR trunk): worked, with a partial-reach caveat

## What was judged
Commit 8cf4697 (2026-09-24, task 4060) rewrote the Password Manager row of the repo table in
`skills/clickup-refinement.md`: `develop` is the PR trunk, `master` is only the deploy line, and the base clone
`C:\projects\passwordmanager` sits on a stale `master` (read via `git show origin/develop:<path>`).
Expected effect: sessions read from `origin/develop` and stop rediscovering the trunk.

## Method (reusable for any project-scoped row)
1. Population: first user message of each transcript in `~/.claude/projects/C--jengo-projects/*.jsonl` carries
   `Project: Password Manager` (correlation header and KNOWN PROJECT CONTEXT, present since about 2026-09-20).
   40 such sessions in the 30-day window.
2. Only BACKLOG sessions read `clickup-refinement.md`. TODO and REVIEW sessions never do, so they cannot credit the
   row, but they show the end behaviour (29 of them after the change (25 with tool activity), none rediscovered the trunk).
3. Per session, from `tool_use` inputs only (never raw-grep the file, the injected skill text matches everything):
   count calls mentioning `passwordmanager` that name `origin/develop` vs `master`. Exclude `MasterKey` /
   `MasterKeyProvider`: the 5512/5513 encryption tasks produce many false `master` hits.
4. Rediscovery = assistant text such as "which branch is the real trunk" or "ApplicationUser on origin/master has no
   IamSubject". Only the originating session (4060, 11:22Z, before the commit) said it.
5. Check whether the new row text appears in a `tool_result` (the phrase "develop` is the PR trunk"). That separates "the row did it"
   from "something else did it".

## Result
- Before the change: 1a6c17fd read the stale master working tree, b2e0e757 read `origin/master`, 4060 rediscovered
  the trunk (f30d59bc already used `origin/develop` on its own).
- After: 4058, 4062, 4068 used `origin/develop` only (14-21 develop reads, 0-1 master), no rediscovery text.

## The reach problem (the useful finding)
Of the three post-change BACKLOG sessions, only 4058 had the row in its tool results. 4062 and 4068 Read the skill
in chunks (`offset 1 limit 60`, `offset 95 limit 100`, `limit 320`) that skipped line 77, and got the fact from
the knowledge notes and memory entry written minutes earlier by the previous session ("base checkout is on master,
70 commits behind, so I'll read only from origin/develop"). A repo-table row alone is a weak channel: a session only
sees it if it Reads that line range. The same fact must also live in a knowledge note named after the repo and in the
memory index, which is what the 4060 session did, and why the verdict is `worked` for the effect but not credited to
the row alone.

## Limits stated in the verdict
n=3 BACKLOG sessions, all within 20 minutes of the commit (one task batch); no Password Manager BACKLOG session ran
after 2026-09-24 in the retained window, so the row has not been tested over time.

## Reuse
Verdict on a repo-row or checkout-trap fix: (a) project sessions by header, (b) split BACKLOG vs the rest, (c) develop vs
master reads per session from tool_use, (d) did the row text reach the session, (e) say so when it did not.
Related: `experiment-gate-verdict-evidence-map-and-append-only-correction-5746.md`,
`experiment-gate-rare-trigger-skill-pitfall-verdict-unknown-scan-method-5857.md`,
`passwordmanager-base-repo-stale-master-checkout-misleads-pre-worktree-reads-1576.md`.
