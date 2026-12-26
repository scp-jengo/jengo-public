---
title: Wrong-PR-citation chain — task-PR misattribution that compounds across agent re-fires
source: Task 869d7xu1j (Step 8 — Domain Rating source decision), 2026-05-10
type: pattern
date_integrated: 2026-05-10
tags: [orchestration, clickup, pr-resolution, agent-failure-mode, verification]
relevance_to_jengo: Operational pattern for the ClickUp-task execution protocol; prevents inheriting upstream agent mistakes when verifying existing PRs.
---

# Wrong-PR-citation chain

## What happened

Task `869d7xu1j` (Step 8 — Domain Rating source decision) had two prior ClickUp comments:

1. `1778419540247` — "PR created: https://github.com/owner/seo-god/pull/**480**" with a summary describing `PrePublishGatePanel.tsx`. That summary was for a *different* task (`869d7xu1t` Step 10).
2. `1778424713296` — "Re-queue diagnosis (status=review, PR #480 open)" — a follow-up agent that trusted comment 1 and re-analyzed CI on the wrong PR.

The actual PR for `869d7xu1j` is **#494** (`feat/869d7xu1j-domain-rating-source`), which had never been mentioned in the comment chain. PR #480's body opens with "Implements **Step 10/18** ... task 869d7xu1t" and was merged days earlier.

Result: the orchestrator kept re-firing the task because the *real* PR's CI was still red and no diagnosis on the correct PR existed. Each re-fire saw a "diagnosis already exists" comment and silent-exited — but the diagnosis was for a wrong PR.

## Root cause

A prior agent pasted a wrong PR link into the wrong task. Every subsequent agent trusted the comment chain instead of independently verifying which PR actually belongs to the task.

## Authoritative resolvers

In order of trust:

1. **Branch name** — `feat/<task_id>-<slug>` is task-bound by the orchestrator's worktree-allocation step. Branch name carrying the task ID **is** the binding.
2. **`gh pr list --search "<task_id>"`** — searches PR titles, branch names, and bodies. Returns the actual PR.
3. **PR body's task-ID claim** — usually present as `Task: [<task_id>](https://app.clickup.com/t/<task_id>)`.

In **decreasing** order of trust:

4. ClickUp comment chains — can compound a single misattribution across N re-fires.
5. Topic-keyword pattern matching — fails when two related tasks share vocabulary (e.g. velocity steps).

## Operational rule

**Before trusting any "PR created: #N" comment in a ClickUp task, run:**

```bash
gh pr view N --repo <owner/repo> --json body,headRefName,state
```

If `headRefName` doesn't match `feat/<task_id>-...` AND the body doesn't contain `Task: ...<task_id>`, the comment is misattributed. Run:

```bash
gh pr list --repo <owner/repo> --state all --search "<task_id>" --json number,headRefName,title,state
```

to find the real PR.

## Why this matters at re-fire scale

The orchestrator re-queues `review`-status tasks every ~24h. A wrong-PR diagnosis silently re-confirms itself across re-fires (reflection-log entries from earlier sessions don't notice they were diagnosing the wrong PR). The longer this runs, the harder it is to spot — the misattribution looks like consensus.

## Cross-connection

Related to the broader "prior reflection-log self-confirmation" failure mode flagged in the review-status misfire short-circuit. Self-reinforcing logs are not evidence; only live tooling output (`gh pr view`, `gh run view --log-failed`) is.
