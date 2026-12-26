---
name: orphan-pr-supersession-check-via-feature-file-presence-not-ancestor-check-1070
description: Verifying a stale feature branch is superseded requires checking whether its named features exist on the target branch, not git merge-base --is-ancestor
metadata:
  type: project
---

Task 1070 (coachingplatform / Coach OS, board 8) asked Jengo to triage two open PRs with no
linked ClickUp task: #30 (small SSRF fix, `fix/ssrf-website-crawler -> develop`) and #9 (a large
3-week-old multi-tenant feature branch, `feat/edino-demo-tenant -> main`, `CONFLICTING`
mergeable) suspected of being superseded.

**The trap:** `git merge-base --is-ancestor <old-branch-tip> origin/develop` returned `NO`, and
`git log origin/develop..origin/<old-branch>` listed dozens of "still missing" commits. Taken at
face value this looks like real unmerged work. But this repo's actual workflow is: a long-lived
branch gets superseded not by a single literal `git merge`, but by many *later, separate* feature
PRs that each independently re-implement/continue pieces of it (confirmed by commit messages like
`Merge remote-tracking branch 'origin/feat/edino-demo-tenant' into task-458-...`) — so the content
lands on `develop` under brand-new commit hashes that share no ancestry with the original branch
tip at all. A pure commit-ancestry check will always say "not merged" here, correctly but
uselessly.

**What actually answers the question:** grep `develop`'s tree for the *files/symbols* the PR
description claims to introduce, and compare `git diff origin/develop origin/<branch> --stat` in
the direction develop→branch (not branch→develop) to see whether the branch is missing lines
develop already has, versus genuinely holding unique lines develop lacks. For task 1070: every
named PR #9 feature had a live, later counterpart on develop (`BrandingContext.tsx`,
`TaalSwitcher.tsx`, `Toetsen.tsx`/`ToetsEndpoints.cs`, `GroepEndpoints.cs`, `PersonaHulp.cs`), and
the stat diff was net -14265/+1076 lines (develop→branch direction), i.e. the branch is missing
huge swaths of what develop already has, not holding a hidden nugget. That confirmed genuine
supersession in under 10 commands, without ever needing `--is-ancestor` to say yes.

**How to apply:** whenever a task frames a stale branch/PR as "probably already superseded,
verify and close" (rather than "cherry-pick or rebase onto develop"), skip straight to the
file/symbol-presence check + directional diff-stat instead of chasing an ancestry proof that a
rewrite-heavy team workflow will never satisfy. Only fall back to hunting for a literal unique
nugget (via `git log origin/develop..origin/<branch> --oneline` read line-by-line) if the
file-presence check finds a named feature genuinely absent from develop.

See also [[gh-pr-list-open-state-false-empty-crosscheck-worktree]] for the sibling problem of a
PR/task link going stale in the other direction (PR exists, no task references it).
