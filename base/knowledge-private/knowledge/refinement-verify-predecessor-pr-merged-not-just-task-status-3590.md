---
name: refinement-verify-predecessor-pr-merged-not-just-task-status-3590
description: A backlog task can cite a sibling PR's not-yet-merged artifacts (a token, a helper, a class) as if they already exist — refinement must check the PR's merge state directly, not just that a predecessor task ID was named
metadata:
  type: project
---

Task 3590 (a client Insights, a client-platform): a follow-up task to 3130's
breakpoint-token audit referenced `--bi-bp-desktop` (1024px) and
`--bi-bp-wide` (1280px) as if they were live tokens in `tokens.css`, because
task 3130's own description said its PR (#1512) already defined them. A
`git grep "bi-bp" origin/develop` across the whole tree returned **zero
hits** — PR #1512 was, and still is, open/unmerged. The task's technical
premise (remap these breakpoints onto those tokens) cannot be started until
that PR lands, but nothing in the task's own text flagged this — it read as
if the tokens already existed.

This is a variant of the standard HARD PREDECESSORS pattern (see
`todo-task-own-dod-requires-pre-implementation-human-goahead.md` and
`refinement-selfcorrect-needs-input-vs-hard-predecessors-check-precedent-first.md`),
but the trap is subtler: the predecessor isn't a `backlog`/unbuilt sibling
task that's obviously still pending — it's a task whose OWN prose already
claims completion ("defines the 4 breakpoint tokens... PR #1512"), because
the task was written the moment the PR was opened, not after it merged. A
refinement pass that only checks "does a predecessor task ID exist and is
it done" will miss this — the predecessor task can look resolved in its own
text while the actual artifact (the PR) is still sitting open.

**Fix applied**: `gh pr view <N> --json state,mergedAt` plus a direct
`git grep` for the claimed symbol/token/class name in `origin/<default-branch>`
— never trust a task description's own "PR #N does X" framing as proof X is
live. Wrote the fork as an explicit `HARD PREDECESSOR` line + first
Done-when checkbox, same as the standard pattern, rather than declining to
refine or routing to `needs input` — the sequencing information is not a
the owner judgment call, so refine straight through.

**Adjacent finding, same session**: the follow-up task's own cited line
numbers (`a client-dashboard.css:2178`) had already drifted (to `:1788`)
because an UNRELATED sibling PR (task 3129's main.css-partial-split, which
also removed 456 lines of confirmed-dead CSS from `a client-dashboard.css`)
merged after this task's description was written. 7 of 8 cited main.css
line numbers still matched exactly (no restructuring touched that file's
line count in the same window) — spot-checking every citation rather than
assuming "some drifted so all probably drifted" or "the file was untouched
so nothing drifted" both would have been wrong. Always re-verify every
cited file:line against current `develop` at refinement time, not just the
ones a first pass happens to sample.

See also [[merge-conflict-split-file-regenerate-from-authoritative-source-3129]]
for the same main.css-split restructuring from the implementation side.
