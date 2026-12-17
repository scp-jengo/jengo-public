---
title: Phantom prerequisite pattern: 'Third X implementation' without the prior infrastructure
type: pattern
---

# Phantom prerequisite pattern: 'Third X implementation' without the prior infrastructure

Generated task descriptions sometimes presuppose infrastructure that has not shipped. Example: a task titled as a later step of a plan said "Third implementation of the channel publisher interface; per-site subscriber list; campaign create-and-send". A grep of the default branch found no publisher interface and no prior implementations, and none of the open PRs introduced one. The "Third" framing was aspirational, written assuming earlier steps would land first (and the plan's step numbering had drifted from what was actually shipped).

Two failure modes:
1. Refuse to act ("blocked on prerequisites"). An orchestrator re-fires the task, the queue stalls, and a needs-input loop develops.
2. Implement only the leaf and stub the missing abstraction, producing code that cannot integrate.

Better: verify every presupposed symbol with a grep on the real target branch before planning. If it is missing, either build the minimal shared abstraction as part of the task (state this in the PR) or record the gap precisely once, with evidence, and proceed with the part that is independent. Prefer one precise gap comment over repeated blocked status flips.
