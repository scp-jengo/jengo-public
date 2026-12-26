---
name: jengo-cloud-workspace-decision-comment-resolved-by-later-commit-3493
description: A backlog task's own decision-proposal comment can be resolved by a direct commit to the shared feature branch the very next day, with the ClickUp/JengoWork task never updated - refinement must diff the ask against git log before drafting a spec.
---

# Task 3493: decision comment overtaken by a same-repo commit the next day

## What happened

Task 3493 ("[Linux] Node-image serves the full portal behind the IAM-gate instead of
bare ttyd") sat in `backlog` with `value`/`effort`/`intent_confidence` already partially
set (8/5/8) and a single prior comment (2026-09-15) posing an open decision: golden-image
route (task 1155, pre-bake portal+node_modules into a snapshot) vs. artifact-download route
(setup-node.sh downloads a checksummed tarball + extracts it at provision time). The comment
asked for the owner's call and named no recommendation.

Git history showed the decision was made and fully implemented the very next day:
commit `20f6b4e` ("Node: run ported portal from versioned, checksummed artifact (taak
3493)", 2026-09-16, authored directly by owner with a Claude Fable co-author line,
on branch `feature/foundation`) implemented the artifact-download route end-to-end -
`setup-node.sh` downloads+verifies+extracts, `jengo-portal.service` runs the portal as the
primary UI on the port the gate already proxies to, ttyd is disabled - and claimed WSL
validation (9/9 checks, 63/63 portal tests). Multiple further commits since then extended
the same pipeline (core-artifact route, shared Linux pool nodes, etc.). None of this ever
touched the ClickUp task - it just kept sitting in `backlog` with a stale open question.

## Why this happens on this repo specifically

`jengo-cloud-workspace` uses a single long-lived `feature/foundation` branch that bundles
many sibling tasks' work as direct commits (see
`jengo-cloud-workspace-foundation-pr-and-manual-deploy-1157.md`) - there is no per-task PR
whose merge would naturally trigger a ClickUp status update or bot comment. A human (or an
agent working directly, unprompted by this task) can resolve exactly the question a task is
asking, implement it, and move on, while the task itself has no mechanism to notice.

## The correct refinement response

Not "already shipped -> close" (a real, named gap remained: `JENGO_KINDS`/role was still a
hardcoded default in `jengo-portal.service`, not sourced from tenant config as the original
ask specified; and validation was WSL-only, never a real the cloud provider node). Not "still needs a
decision" either - the decision was already made and executed. The right move was to:

1. Verify the claimed resolution against primary sources (`git log --oneline -- <path>`,
   `git show --stat <sha>`, grep the current HEAD for the specific requirement's
   implementation state) rather than trusting the stale comment or assuming nothing happened.
2. Diff the ORIGINAL ask against what's actually implemented, field by field (here: the
   comment's "two options" were resolved; the description's four scope items were 3/4 done).
3. Re-scope the title/description down to only the genuinely remaining, concrete gap(s) -
   never re-describe already-done work as fresh backlog, and never draft a spec for the
   whole original ask when most of it is history.
4. Post one comment naming what shipped (commit + date), what's still open, and why -- this
   is the reconciliation record a human scanning the task needs, since the task's own text
   no longer matches reality without it.

## Reuse

Before drafting any spec for a `jengo-cloud-workspace` backlog task with prior comments
about an open decision or a referenced predecessor task/commit: `git log --oneline --all
--grep="taak <task-id>"` (commit messages on this repo tag their originating task number)
and `git log --oneline -- <files the description names>` first. This generalizes past this
one repo too: any org where task-tracking and version control are decoupled (no per-task PR
gate) can develop this exact drift, and only a direct git check - not the task history -
catches it.

## Connections

Sibling pattern (same underlying disposition-menu extension: refine-by-rescoping instead of
already-shipped/needs-input binary) but different mechanism -
[[jengo-live-meeting-board6-large-initiative-already-underway-rescope-3720]] (a large
multi-task initiative already ~90% built elsewhere) vs. this case (a single decision,
resolved by one direct commit on the same repo/branch, one day after the question was
posed). See also [[jengo-cloud-workspace-foundation-pr-and-manual-deploy-1157]] for why this
repo's workflow makes the drift possible at all.
