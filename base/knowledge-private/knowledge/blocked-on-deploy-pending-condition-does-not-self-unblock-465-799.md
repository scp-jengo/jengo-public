---
title: A task parked at `blocked` on a "deploy pending" condition does not self-unblock - verify the condition when the task resurfaces as a predecessor (JengoWork 465 / 799)
source: JengoWork task 799 (board 3, TaskManager, BACKLOG refinement) + task 465 (blocked since 2026-08-18)
type: pattern
date_integrated: 2026-08-27
tags: [taskmanager, jengowork, refinement, blocked, predecessor, evidence-gate, orchestration]
relevance_to_jengo: Refinement of a superset ticket is the natural moment to clear a stale block on the subset sibling; otherwise the superset is gated on a predecessor nobody will ever advance.
---

# Blocked-on-condition tasks do not unblock themselves

## What happened

- Task 465 ("Render the task description as formatted Markdown") had a code-complete PR #4
  (<github-org>/taskmanager) with 7 evidence files attached. It was bounced 3x by the
  [EVIDENCE GATE] because the deployed jengo-agi predated PR #90 (the gate's attachment-endpoint
  fix). The last comment (2026-08-18) set `blocked` and wrote: "Unblocks automatically once the
  next self-deploy cycle picks up commit 8f0b9729 or later".
- Nothing unblocks automatically. Nine days later (2026-08-27) jengo-agi was at v0.1.66 /
  afffaf9 (PR #90 is an ancestor, checked with `git merge-base --is-ancestor`), and 465 was still
  `blocked`. No dispatcher polls `blocked` tasks; a human would have to notice.
- the owner then filed task 799 ("descriptions look like raw markdown ... want them formatted and
  a WYSIWYG editor") - a strict superset of 465. Refining 799 in isolation would have named 465
  as HARD PREDECESSOR and left the whole chain stuck behind a block whose condition was already
  met.

## Right play (applied on 799)

1. Dedup scan on the list found 465 at `blocked` (orderindex 5 >= refined's 2) - pitfall #14
   (partial-overlap sibling at advanced status): audit line, HARD PREDECESSOR, scope 799 to
   the net-new WYSIWYG part only.
2. Re-verify the block's own stated condition against live state, not the comment's prediction:
   deployed commit from `C:\deployed\jengo-agi\self-deploy-state.json` + `git merge-base
   --is-ancestor <fix-sha> <deployed-sha>`; evidence attachments via the native
   `GET /api/items/{id}/attachments` (the v2 task GET never returns attachments - it came back
   with 0 while the native route listed 7).
3. Confirm the PR still merges cleanly: `git merge-tree <base> HEAD origin/main` and count
   conflict markers (0 here). GitHub's own `mergeable` field was `UNKNOWN` - stale, not a verdict.
4. One ASCII comment on the sibling naming the met condition + `PUT status=review`, so the
   review dispatcher picks up PR #4. Then refine the superset normally and rest at `refined`.

## Rule

When a HARD PREDECESSOR you are about to name sits at `blocked` and its last comment states a
concrete unblock condition (deploy of commit X, PR Y merged, credential Z), check that condition
live before writing the predecessor line. If met: unblock the sibling (comment + status) in the
same session. A predecessor chain is sequencing, not a `needs input` trigger - but a predecessor
blocked on a satisfied condition is dead sequencing and must be repaired, not just cited.

## Related

- [[jengowork-f24-evidence-gate-wrong-attachment-endpoint-459]] - the gate bug that caused the block
- [[refinement-partial-overlap-sibling-at-advanced-status]] - pitfall #14 shape used for 799
- [[cross-task-dependency-unblock-audit-trail-lives-on-blocking-task-780]] - the unblock comment goes on the blocked task
