---
title: A human override comment authorizes proceeding, but its facts can be stale: verify live state before acting
type: pattern
tags: [orchestration, human-in-the-loop, verification, stale-state]
---

# Human-override comments can be stale

## Pattern

An orchestration protocol says: if a human comment posted after an automated "blocked" marker explicitly overrides it, treat the block as superseded and proceed. That is right, but it assumes the human's instruction reflects current reality. It does not always.

## Case

A bug fix landed through a fresh minimal PR and was confirmed the same day. Days later an automated blocked marker fired anyway, from a stale loop counter, and the task fell back to `todo`. Months later the other, stuck PR (the larger bundle the fix had forked away from) had its conflicts resolved and was merged by someone else, with no comment recorded on the task. Later still, a human looking at a task still sitting at `todo` wrote "resolve the PR conflicts and then move to review again". A reasonable instruction given what was visible, but the conflicts had been resolved months earlier. Following it literally would have wasted a cycle finding nothing to do.

## Rule

An override authorizes proceeding; it does not certify that the situation it describes is still true. Before executing the literal instruction, fetch the referenced PR state (`gh pr view --json state,mergeable,mergedAt`) and compare live code with the acceptance criteria. If the blocker is still live, do exactly what was asked. If it already cleared (merged, fixed, resolved through a channel that never touched the tracker), say so explicitly in the reply and route by what is actually left, crediting the intent without pretending the stale mechanism still applies.
