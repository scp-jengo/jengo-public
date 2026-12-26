---
name: owner-wp-theme-branch-reconciliation-3406-active-wip-exception-plus-cross-task-supersede
description: Task 3406 (owner-wp-theme, 5 branches) - first branch-reconciliation task with a genuine from-scratch Merge case, a cross-task Supersede resolved via a DIFFERENT task's open PR, and the first "leave an active WIP branch alone" exception to the Merge/Supersede/Abandon framework.
metadata:
  type: project
---

Task 3406 confirms the general execute-directly pattern
([[backlog-reconcile-ticket-vs-code-execute-directly-not-spec-3004]],
[[branch-reconciliation-resolved-inline-backlog-plus-cherry-pick-obsolescence-3171]]) but adds two
variants not yet covered by the ~13 prior branch-reconciliation tasks on other repos, all of which
were either 100% false-positive or had at most one real code fix hiding behind a broken PR.

## New: a genuine from-scratch Merge, not just a false positive

`wp-install-snapshot-2026-03` was a real, never-shipped ~9 days of local WP-install work (a human
commit capturing drift between a live FTP-deployed WordPress install and git — see the commit's own
message for why: "9 days of work that existed nowhere in git"). Unlike every prior
false-positive-class branch, this one's diff against develop was genuinely non-empty and added real
content (2 new page templates + a meta-boxes file, ~2284 lines). `git merge origin/develop --no-edit`
produced a clean auto-merge (no conflicts, despite 18 commits of drift) because the branch and
develop had touched almost entirely disjoint files. Verified with `php -l` on every changed file and
a duplicate-function-definition grep on the one file both sides touched (`functions.php`), then
pushed and opened a PR (not merged) - genuinely new/uncertain-provenance content still needs a
human's eyes before landing, same routing rule as [[sinema-branch-reconciliation-3395-wrong-head-pr-masks-real-fix]].

## New: two branches resolved as Supersede via a DIFFERENT task's open PR, not the branch's own PR

`fix/3084-coaching-jsonld` and `fix/3069-robots-meta` each had their OWN PR closed unmerged. The
naive read would be "abandoned, delete." But the same fixes had separately landed on `rebuild/2026`
(a long-lived redesign-preview branch) via differently-named PRs, and — critically — an entirely
unrelated-looking OPEN PR (#18, filed under task 3108, titled "Reconcile develop vs rebuild/2026")
was already hand-applying that exact content onto `develop`. Confirmed by diffing PR #18's actual
changed lines against each stale branch's own commit content (same `wp_robots` filter approach,
same coaching-page JSON-LD fields) before deleting — a PR-number/title match alone is not enough
per [[sinema-branch-reconciliation-3395-wrong-head-pr-masks-real-fix]]'s "empty diff" trap; here the
verification needed was the opposite direction (confirming REAL content match with a differently-scoped PR), not ruling out a fake one.
**Lesson: before deleting a branch whose own PR closed unmerged, check open PRs across the WHOLE repo
(`gh pr list --state open`) for content overlap, not just a same-numbered or same-titled one.**

## New: explicit refusal to force Merge/Supersede/Abandon on an active human-owned WIP branch

`rebuild/2026` (28 ahead/26 behind) is the owner's own actively-committed homepage-redesign branch
(last commit 4 days before this task, by him). It is not stale, not at risk of loss, and its two
already-shippable pieces are already tracked by task 3108/PR #18's own pending the owner decision. None
of the task's three named options fit: Merge would preempt a decision reserved for the owner and
require reviewing ~25 unfinished redesign commits nobody asked to be reviewed; Abandon/delete would
destroy live, wanted work; Supersede doesn't apply (it's the source, not a copy of already-superseded
work). Resolution: explicitly left untouched, with the reasoning recorded in both the task's own
description and its comment, rather than forcing an artificial choice to satisfy the task's own
"every branch needs a decision" framing.

**Generalizable rule for future branch-reconciliation tasks:** if a flagged branch's most recent
commit is BY A HUMAN and recent (days, not months), and/or it is already the explicit subject of a
separate open task/PR's own pending decision, that is a 4th legitimate outcome distinct from
Merge/Supersede/Abandon - "no action, tracked elsewhere" - and should be named as such rather than
mechanically forced into one of the three framework options. Don't let a task's own literal
completion criteria ("every branch merged or deleted") override a judgment call that a live decision
belongs to the human, not the reconciliation task.

See also [[a client-insights-branch-reconciliation-3391-10th-false-positive-plus-main-deletion-near-miss]]
for the "don't bulk-delete off a raw `--no-merged` list, always name branches explicitly" safety rule,
which this session followed (each of the 3 deletions was an individually-named `git push origin
--delete`, not a loop).
