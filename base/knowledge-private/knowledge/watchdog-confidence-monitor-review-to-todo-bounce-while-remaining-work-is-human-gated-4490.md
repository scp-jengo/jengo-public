---
title: Watchdog 4490 - the confidence monitor (5275) bounces review back to todo forever when the remaining work is human-gated; verify + merge the finished half, narrow the ticket, park at needs input
source: JengoWork task 4490 (board 3) watchdog run 2026-10-13, <github-org>/taskmanager PR #314 (merged as a65e7dd)
type: pattern
date_integrated: 2026-10-13
tags: [watchdog, taskmanager, confidence-monitor, loop-threshold, needs-input, partial-delivery, merge-conflict-drift]
relevance_to_jengo: a task that is half code-complete and half "needs the owner's go-ahead to deploy" trips the loop counter even though no agent is misbehaving; the existing watchdog patterns (F/H/K/I/M) each miss it.
---

# What happened

Task 4490 (epic: prove To Do -> Testing automation end to end) was split on 2026-10-02 (4766/4767). On 2026-10-12 a TODO session built the TaskManager half (PR #314: 33-case scenario test, docs, audit script, one real server fix), moved it to `review`, and honestly set `implementation_confidence` 45 because the live run needs the owner's go-ahead to deploy three jengo-agi PRs. The cross-stage confidence monitor (task 5275) then posted `[CONFIDENCE] implementation_confidence dropped to 45 < threshold 80: sent back from 'review' to 'todo' for rework` and the task sat at `todo` with an unreviewed, CLEAN PR. Three dispatches, zero reviewer verdicts, nothing left that an agent could do.

## Core Claims
1. **The loop is structural, not a defect in the work.** Honest confidence stays < 80 as long as a human-gated criterion (deploy go-ahead, shortcut-policy decision) is open, so the monitor returns the task to `todo` every time it reaches `review`. Raising the score to pass the gate would be dishonest; another TODO dispatch can only repeat the same hand-off.
2. **None of the existing watchdog patterns fits exactly.** F/J need `review` status with zero verdicts (the monitor already moved it to `todo`); H/K need a reviewer verdict; I needs zero PRs; M needs a draft PR. The right sequence is 1.6a (independently verify the open PR and merge it) + the "residual" routing of 2.E (mark the merged scope DONE, narrow the description to the residual) + park the residual at `needs input` because a human owns the next move.
3. **Verification takes long enough for develop to move.** The full TaskManager suite is ~4.5 min; between the first green run and `gh pr merge`, develop gained a commit that touched AGENT_PROGRESS.md and BoardsController.cs -> `GraphQL: Pull Request has merge conflicts` (`gh pr view` had said `mergeable: UNKNOWN`, which is not CLEAN). Fix: `git fetch`, `git merge origin/develop --no-edit` (never rebase), resolve AGENT_PROGRESS.md keeping both entries (diff3 markers `|||||||` appear in this repo: delete all four marker lines, keep the blocks in date order), rebuild with `--no-incremental`, rerun the full suite, push, merge. Check `git rev-list --left-right --count HEAD...origin/develop` right before merging.
4. **The status move to `needs input` needs the actor's OWN comment first.** PUT status returned 200 with `{"gate":"comment","missing":["comment"]}` (no `err` key) until the watchdog posted its comment; then the same PUT landed. Post the diagnosis comment BEFORE the status PUT on explanation lanes.
5. **Failure triage for the full suite:** the 3 `WorkflowPolicyEngineApiTests` failures were proven pre-existing by finding the open PR (#318, task 5335) whose diff touches exactly those three test names, not by trusting the PR body.

## Process notes
- `gh` default token is <ambient-account> and cannot see <github-org>/taskmanager (silent `[]` / "Could not resolve"). Use vault entry, parse first `{` to last `}`, write the token to a file (Windows Python needs `C:\...` paths, not `/c/...`), delete the file at the end.
- Log search by task id: grep for `^Task: .*\(4490\)` with the Grep tool; a plain `grep 4490` matches UUIDs and a shell loop over thousands of logs times out.
- The agent log header said `RATE_LIMITED` for the session that actually finished and opened PR #314 - the status label is unreliable, read the tail.
- The worktree self-report POST needs a JSON body with escaped backslashes (`C:\\projects\\...`) or it returns `invalid JSON body`.

## Connections
[[taskmanager-e2e-pipeline-4490-confidence-autoadvance-drops-review-evidence-and-deployment-lane-let-agents-skip-testing]], [[taskmanager-5382-auto-advance-evidence-audit-script-also-blocks-and-predecessor-pr-314-unmerged]] (its HARD PREDECESSOR is now on develop), [[loop-threshold-counts-linear-pipeline-as-loop]].

## Actionable Takeaways
- Watchdog on a `todo` task with an open CLEAN PR, a `[CONFIDENCE] ... sent back` comment and an open human-gated question: verify + merge the PR, rewrite the description to the residual (ASCII only, re-GET for `??`), post the comment, then `needs input`. Do not re-dispatch a TODO session.
- Never judge "mergeable" from `UNKNOWN`; merge failure with conflicts is a drift signal, handled by merge-not-rebase and a full re-verify.

## Update 2026-10-17 (task 5399): the doubt can be a PREMISE, not a human-gated deploy

Task 5399's title ("remove the busy lane") and its written spec (Timeline, epic 5402) described different work. A session built the spec (PR #479, CLEAN, tests green), split the title's work off as #5731, scored 66 and was bounced review -> todo by the monitor. The next TODO dispatch had no code to write: the residual doubt was a decision (reuse the existing due date as the "target_date" vs a new column; retitle the card). What worked: (1) re-verify the PR yourself in its worktree (clean rebuild, API tests, tsc, vitest) so the score rests on fresh evidence; (2) a search for a confirming source (meeting transcripts via the jengo-meeting search tools) - none existed, so do not raise the score on a hunch; (3) re-score honestly (66 -> 72, still < 80), post the one-line `**What I need from you:**` ask (reversible default already built, extra detail collapsed), then `needs input` + score in one PUT. Re-queuing to review at < 80 only re-arms the bounce.
