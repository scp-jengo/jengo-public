---
title: A human "approved" comment on an ops/cleanup task does not mean the approved action was ever run
source: task 3830 (Dev-server C: incident 20-09 restanten reviewen), JengoWork board 44, 2026-09-29
type: pattern
date_integrated: 2026-09-29
tags: [ops, disk-cleanup, review-protocol, approval-tracking, no-pr-task]
relevance_to_jengo: closes a blind spot in the review-dispatch protocol that is specific to non-code/ops tasks with an explicit human approval gate
---

# A human "approved" comment on an ops/cleanup task does not mean the approved action was ever run

## Core Claims

1. On a no-PR ops/cleanup task, a bare "approved" comment from the owner is a decision, not an
   execution record. Nothing in the JengoWork task model marks whether the approved script/command
   was actually run afterward — the next session has to check the filesystem/live state itself.
2. Multiple agent sessions can each move the task forward on a NEW sub-finding (a follow-up
   investigation, a fresh destructive-action ask) while never going back to check whether the
   OLDER, already-approved action from an earlier session was carried out. Each session's own
   scope was the new finding, so the stale approved-but-unexecuted item silently falls through
   the cracks between sessions.
3. This is the ops-task sibling of the "GENERALIZED VERDICT NEVER ACTUATED CHECK" already in the
   review protocol (which covers a code-review verdict never resulting in a status change) — but
   it is about an approved OPERATIONAL ACTION never being executed, not a status field.

## Key Concepts

- **Approval vs. execution**: a ClickUp/JengoWork "approved" comment records a decision at a point
  in time. It says nothing about whether the corresponding script/command was run — that has to be
  independently verified against live state (does the target file/directory still exist? does the
  script's own manifest show `dry-run` for every row instead of `deleted`?).
- **Dry-run-by-default scripts with a re-verification gate**: `C:\ops\task3830-apply-delete.py` is
  a good example of the right shape for an agent-executed destructive action — it defaults to
  dry-run, requires an explicit `--execute` flag, and re-checks each candidate immediately before
  deleting it (HEAD sha unchanged since analysis, clean git status, untouched >7 days). This
  re-verification is what makes it safe to actually execute EVEN SEVERAL DAYS after the original
  analysis and approval — anything that changed in the meantime is automatically skipped, not
  blindly deleted.

## Architecture / Mechanism

On task 3830: the original review (2026-09-20) proposed deleting 114 provably-already-merged task
clones (~23.6 GB) via a guarded script, and asked for approval. the owner replied "approved"
(2026-09-23). Two later sessions (2026-09-26, 2026-09-27) picked the task back up, but both moved
straight to NEW findings (347 non-git dirs, 2 additional specific clones) and asked for FRESH
approval on those — neither one checked whether the OLDER, already-approved 114-clone deletion had
actually been run. It had not: the script's own manifest (`task3830-delete-manifest.csv`) showed
115 rows, all `dry-run`/`skipped`, zero `deleted`, as of this session start.

A secondary discrepancy surfaced while re-verifying before executing: a 2026-09-26 session's manual
per-repo check had flagged `whatsappbridge-3305` as "KEEP" based on its ClickUp task still showing
status "testing" — but the original 2026-09-20 analysis had already proven (via `git cherry`
equivalence AND a live GitHub PR merge check, `gh pr view 17` → `MERGED 2026-09-11`) that this
worktree's only commits were already squash-merged into develop. The ClickUp-status-only check was
the less rigorous of the two, and was wrong to treat as an override — a task sitting in "testing"
status doesn't mean its underlying git branch/worktree is still needed; the code already landed
on develop regardless of where the ClickUp workflow item sits.

## Implications for Jengo

When a review-dispatch session lands on a no-PR ops/cleanup task that has a prior human "approved"
comment, don't just check whether the CURRENT open ask still needs fresh approval — separately
verify whether the item(s) covered by the EXISTING approval were ever actually executed. Read the
approval's own scope carefully (what exactly did the human say yes to?), then check live state
(does the manifest show `deleted` rows? does the target still exist?) before assuming either "it's
done" or "it's still blocked."

When a later session's own quick/manual check conflicts with an earlier session's more rigorous,
cross-validated analysis (git-level proof + live GitHub API confirmation) for the SAME item, prefer
re-verifying the rigorous claim directly (in this case, a 10-second `gh pr view` call) over
defaulting to the more recent but shallower caution — but always re-verify, don't just pick the
older analysis by default either.

## Connections to Existing Knowledge

- Sibling of the review protocol's "GENERALIZED VERDICT NEVER ACTUATED CHECK" (a stated status
  transition never actuated) — same shape, but for an approved ops action instead of a review
  verdict.
- Sibling of `decision-needed-triage-resolve-not-bounce-2945` (resolve executable decisions rather
  than re-bouncing to needs-input) — but that memory is about lane-permission technicalities;
  this one is about literally checking whether prior-approved work was ever carried out.

## Actionable Takeaways

- On any ops/cleanup task review: before drafting a status-change comment, grep for the task's own
  prior approval comments and check the CURRENT state of whatever they approved, not just the
  newest open ask.
- A script with dry-run-by-default + an explicit execute flag + a live re-verification gate per
  candidate (HEAD sha match, clean git status, "untouched recently" check) is safe to run days
  after the original analysis and approval, precisely because it re-derives safety at execution
  time rather than trusting the stale analysis blindly.
