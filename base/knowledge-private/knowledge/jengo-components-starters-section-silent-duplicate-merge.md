---
title: jengo-components COMPONENTS.md "## starters" section — silent duplicate-header auto-merge
task: 713
date: 2026-09-05
---

## What happened

While finishing task 713's PR #26 (`starters/node-api/`), the branch needed merging with
`origin/main` twice in one session because two sibling starter-scaffolding PRs (#27
`wordpress-plugin`, task 715; #29 `nextjs-app`, task 714) each merged into `main` while #26 was
still open. Both times, `git merge origin/main` **did not flag a conflict** on `COMPONENTS.md`
even though the result was semantically broken: the file ended up with **two separate
`## starters` section headers**, each with its own table, because each sibling PR's own commit
had independently added a brand-new `## starters` section (with its own header line) rather
than adding a row to an existing one. Git's line-based diff sees two non-overlapping insertions
at different line offsets and merges them cleanly — it has no way to know both express the same
top-level table.

The second occurrence was worse: the two sections used **different table schemas**
(`| Folder | Contents |` two-column vs. `| Starter | Source | Quality | Description |`
four-column, matching every other section in the file), so even a human skimming the diff could
miss that they were meant to be the same table.

## Why this keeps happening

Every other section in `COMPONENTS.md` (`dotnet/auth`, `react/chat`, etc.) already exists once
`main` has any component in that category, so a new PR naturally finds the section and adds a
row. `## starters` was new territory as of the first starter PR — the second and third starter
PRs were each independently scaffolded from an agent's own reading of the file, saw no
`## starters` section had landed yet (their own base branch predated the first one merging), and
each wrote their own from scratch.

## Fix applied

Manually consolidated to one `## starters` section using the 4-column
`Starter | Source | Quality | Description` schema (matching the rest of the file) with all
three rows, each time this was hit.

## Generalizable lesson

When merging/rebasing a long-lived branch against a shared catalog file like `COMPONENTS.md` in
this repo, don't just trust a clean `git merge` — **always re-grep for duplicate `## ` headers
after every merge** (`grep -n "^## " COMPONENTS.md | sort | uniq -d` on the header text) before
committing. A conflict-free merge is not proof the result is semantically correct when multiple
concurrent PRs each add a "new" top-level section that should have been one.

Longer-term structural fix (not applied this session, flagged for a future task): a single
shared `## starters` section with a placeholder row/comment on `main` right now would make every
future starter PR a same-section row-add instead of a section-add, closing this gap at the
source. Same risk pattern would apply to any other brand-new top-level category the first PR of
its kind introduces.

## Related

- [[jengo-components-node-api-prisma7-postinstall-gap-713]]
- `jengo-registry-machine/pr-dependencies.md` already documents a narrower version of this class
  of conflict for `dotnet/consent/` (task 688 + task 687, same folder, different files) — this is
  the same root cause (concurrent sibling PRs touching one shared catalog file) but the failure
  mode here is a *silent* semantic duplicate, not a flagged textual conflict.
