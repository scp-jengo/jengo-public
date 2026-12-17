---
title: Wrong-PR citation chains compound across agent re-fires
type: pattern
tags: [agents, orchestration, verification, pull-requests]
---

# Wrong-PR citation chain

## What happened

A task had two earlier comments: an agent posted "PR created: #A" with a summary describing a different task's feature, then a second agent trusted that and re-analysed CI on the wrong PR. The real PR for the task (#B) was never mentioned. The orchestrator kept re-firing the task because the real PR's CI was red and no diagnosis existed for it; each re-fire saw "a diagnosis exists" and exited silently.

## Root cause

One agent pasted a wrong PR link into the wrong task, and every later agent trusted the comment chain instead of verifying which PR belongs to the task.

## Authoritative resolvers, in decreasing trust

1. Branch name: `feat/<task_id>-<slug>` is bound to the task when the worktree is allocated.
2. `gh pr list --search "<task_id>"`: searches titles, branches and bodies.
3. The task ID claimed in the PR body.
4. Comment chains: one misattribution can compound across N re-fires.
5. Topic keyword matching: fails when two related tasks share vocabulary.

## Rule

Before trusting any "PR created: #N" comment:

```bash
gh pr view N --repo <owner/repo> --json body,headRefName,state
```

If `headRefName` does not carry the task ID and the body does not name it, the comment is misattributed. Find the real PR with:

```bash
gh pr list --repo <owner/repo> --state all --search "<task_id>" --json number,headRefName,title,state
```

## Why it matters at re-fire scale

An orchestrator that re-queues tasks periodically makes a wrong diagnosis re-confirm itself, and it starts to look like consensus. Self-reinforcing logs are not evidence. Only live tool output (`gh pr view`, `gh run view --log-failed`) is.
