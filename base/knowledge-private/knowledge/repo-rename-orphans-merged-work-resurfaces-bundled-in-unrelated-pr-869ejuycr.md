---
title: Repo rename/recreate orphans already-merged work, which resurfaces bundled inside an unrelated PR built on a stale branch
source: task 869ejuycr (WhatsApp bridge Whisper transcription), review session, 2026-08-26
type: pattern
date_integrated: 2026-08-26
tags: [github, repo-rename, scope-check, review, stale-branch, whatsapp-bridge]
relevance_to_jengo: review protocol already has extensive "stacked PR base branch deleted" and "scope mismatch" checks scoped to a single repo's branch lifecycle — this is the repo-level variant, which none of those checks catch, and which looks identical to ordinary scope creep unless traced back
---

# Repo rename/recreate orphans already-merged work, which resurfaces bundled inside an unrelated PR built on a stale branch

## Core Claims

1. A GitHub repo rename (`whatsappbridge` → `whatsapp-bridge`, plus a `master`→`develop`+`main` branch-model change) is not a transparent, PR-history-preserving event in every case — this instance left old PR numbers unresolvable (`gh pr view 53` → "Could not resolve to a PullRequest") even though the underlying *commits* were still reachable from any branch that had them as ancestors before the rename.
2. Two ClickUp tasks (869cfzz29, 869efnkj2) had already been implemented, reviewed, merged (real merge commits exist in history), and moved to ClickUp status `testing` — but after the rename, **neither task's work exists anywhere reachable from the new repo's `develop` or `main`**. The merge had landed on a branch/ref that the rename orphaned.
3. The only surviving copy of that already-approved work was as ancestor commits on a THIRD, unrelated task's stale worktree branch (869ejuycr, opened ~untouched for weeks, then picked up and built on top of by an agent completing a Whisper-transcription feature).
4. Reviewing task 869ejuycr's PR therefore showed a diff containing ~370 lines of genuinely unrelated, unannounced feature work (a `SendReplyAsync` quoted-reply method, a `deploy.py` smoke-check hardening pass) — structurally identical to the SCOPE CHECK protocol's "5-minute PR is actually a 25-commit sync" trap, but with a materially different correct response.

## Key Concepts

- **Base-branch-sync scope mismatch** (already documented, e.g. task 869dfmwnx/PR#518): unannounced bundled content is USUALLY noise from merging a stale base branch forward — the fix is to strip it out and cherry-pick just the task's own commit onto a fresh branch.
- **Repo-rename orphaning** (this pattern): unannounced bundled content can instead be the ONLY surviving copy of separately-completed, already-approved, already-"testing"-status work that has no other path back to the current default branch. Stripping it out here would not simplify the PR — it would **delete already-shipped work a second time**, permanently, with no other recovery path (unlike the stacked-PR-base-deleted case, where the dead PR's own head branch still exists untouched and can be re-targeted).

## Key Relations

- A repo rename event does NOT imply commit-graph continuity is preserved for orphaned refs — verify with `gh api repos/<owner>/<repo>/compare/<default>...<any-old-branch>` before assuming "the rename carried everything forward."
- ClickUp status `testing` for a task is NOT proof its code is reachable from the current default branch — it only proves it was true at some point, possibly against a repo state that no longer exists in the same shape.
- `gh pr view <old-number>` returning "Could not resolve" is a distinct signal from "PR was closed unmerged" — the former can mean the whole PR record itself didn't survive a repo-level event, not that a human rejected it.

## Architecture / Mechanism

Detection sequence used this session:
1. `gh pr diff <N>` showed far more content than the task's own scope (SCOPE CHECK trigger).
2. `gh pr view <N> --json commits` broke the diff into individual commits — several referenced OTHER ClickUp task IDs by name in their messages/AGENT_PROGRESS.md entries.
3. Checked those other tasks' live ClickUp status: both `testing` (implying "already done elsewhere").
4. Searched for a surviving PR/branch for either task: `gh pr list --search <taskId>` (empty) and `gh pr list --state all` (only 5 PRs total in the repo, none referencing either task).
5. Checked whether the content already existed on `develop`/`main` by grepping the file at both refs for a distinctive symbol (`SendReplyAsync`) — absent on both.
6. Concluded: this PR is the ONLY place this already-approved work currently exists in a form that can reach the new default branch.

## Implications for Jengo

- Before applying the SCOPE CHECK protocol's default remedy (strip the unrelated commits, cherry-pick just the task's own commit onto a fresh branch), check whether the "unrelated" commits reference OTHER ClickUp task IDs, and if so, check those tasks' current status and whether any OTHER PR/branch in the repo carries the same content. If the bundled work is the sole surviving copy of separately-approved work, the correct action is to **review it too, verify no duplication/conflict, and merge it bundled** — documenting the bundle explicitly in the review comment — rather than strip it and orphan it a second time.
- When this happens, post a short informational comment on the OTHER tasks noting where their code actually lives (a bundled PR in a different-looking branch name) — a future reviewer for those tasks, finding no PR via a normal search, could otherwise re-implement already-shipped work from scratch.

## Connections to Existing Knowledge

- Complements [[stacked-pr-base-deleted-auto-close-recovery]] — that pattern is about a sibling PR's OWN head branch surviving a base-branch deletion within the same repo; this pattern is about a whole-repo rename orphaning content with NO surviving branch reference at all, discovered as a byproduct of an unrelated review.
- Complements the SCOPE CHECK section of the review protocol (5-minute-PR-is-actually-a-sync trap) — same detection trigger (diff far exceeds task's stated size), opposite correct remedy in this specific sub-case.
- Sibling finding, same session: [[whatsapp-bridge-getmessages-fallback-branch-missing-new-field]] (if written) — a second, unrelated bug in the same PR: the SQLite-fallback branch of `/api/wa/getMessages` never got the new `transcript`/`mediaKey` fields the PR added to the primary in-memory response shape, so the agent's actual read path loses the transcript on every post-deploy fallback until a chat gets a fresh message. Same underlying class as the CLAUDE.md-documented "SIBLING-SAVE-PATH-SHARES-UNFIXED-BUG" / "TWIN-ENTITY-EDITOR-ASYMMETRIC-FIX" checks, but the two divergent code paths are two branches of the SAME method rather than two different files/endpoints — worth noting as a sub-variant since it's easy to assume "one method = one contract" and only check the primary/happy-path branch.

## Actionable Takeaways

- When a PR's diff scope-mismatches the task, before defaulting to "strip and re-split," grep the extra commits' messages/progress-log entries for other ClickUp task IDs and live-check those tasks' status + whether any other surviving PR/branch carries the same content.
- A repo rename is a repo-level event that can break `gh pr view <old-number>` resolution entirely, unlike a normal branch delete/close — treat "PR number doesn't resolve" as ambiguous (could be human rejection, could be repo-event orphaning) and check commit-graph reachability before concluding either way.
- Within one endpoint/method, when a new field is added to the "happy path" return shape, always check for a second return branch (a cache-miss/fallback/degraded-mode path) in the SAME method — it is exactly as easy to leave stale as a genuinely separate sibling method, and just as invisible to a diff-only read since the fallback branch itself is usually untouched by the PR.
