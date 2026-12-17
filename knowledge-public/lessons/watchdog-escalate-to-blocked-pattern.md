---
title: Watchdog escalate-to-blocked: stop re-posting a diagnosis nobody can execute
type: pattern
tags: [agents, watchdog, loop-termination]
---

# Watchdog escalate-to-blocked pattern

## Core claim

A watchdog's job is to break loops, not to document them more thoroughly. On the third watchdog run for a task whose diagnosis is already fully posted, and whose execution needs something the host does not have, move the task to `blocked` instead of posting the same runbook a fourth time.

## Example

A PR was stuck in a conflicting rebase loop. Earlier runs: three no-op dispatches (usage limit), three identical "changes requested" reviews, two watchdog runs posting increasingly detailed runbooks without executing them. What blocked autonomous execution:
- one file needed a semantic merge of two different app structures, which needs spec validation
- the lockfile had to be regenerated on Linux, and the host had no WSL; regenerating on Windows drops platform-specific optional entries that Linux CI needs
- a second PR was based on this branch, so a force-push would break it

## Decision rule

```
if watchdog_run_count >= 3
   and a prior watchdog comment already contains a complete runbook
   and execution is blocked by environment or by a judgment call:
   move the task to blocked, post a short comment pointing at the runbook
```

## When NOT to escalate

- The runbook has not been posted yet: post it first.
- The blocker is mechanical (a pending merge, a CI flake): fix it.
- All earlier failures were usage-limit no-ops and nobody has really attempted the work: escalate only after the next real attempt fails.

## Takeaways

1. Track the number of earlier watchdog comments; two or more with a complete runbook means default to `blocked`.
2. An environment-fitness check is a legitimate blocker.
3. Irreversible actions with downstream blast radius (force-pushing a branch others build on) are correctly refused.
