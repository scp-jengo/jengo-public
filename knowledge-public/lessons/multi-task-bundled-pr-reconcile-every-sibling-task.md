---
title: Multi-task bundled PR: the closing session updates only one sibling task's tracker state
type: pattern
---

# Multi-task bundled PR: the closing session updates only one sibling task's tracker state

A single PR can bundle two or more task IDs in its title or branch name (for example `[A][B]` or `[A/B/C]`) when they share one implementation unit. A later session that merges that PR, for instance to resolve a conflict after other PRs landed first, naturally centres its verification and tracker write-back on the one task it was dispatched for. The sibling task keeps its old status and comments even though the same merge delivered its acceptance criteria.

Detection: when a PR search finds an open or just-merged PR whose title or branch names more than one task ID and you were dispatched for only one, fetch each other ID after the merge and check whether its tracker state reflects it.

Handling: verify each sibling independently against its own definition of done and write back to each with its own comment. Do not copy the sibling's conclusion; the tasks can route to different final statuses from the identical merge commit (one to testing, one to needs-input because it also required a live migration outside agent authority). The bracket syntax does not matter; scan title and branch for any multi-ID grouping. Treat the bracket list as a checklist, and a mixed review history across siblings is normal.
