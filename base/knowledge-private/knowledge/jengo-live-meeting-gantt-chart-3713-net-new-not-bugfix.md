---
name: jengo-live-meeting-gantt-chart-3713-net-new-not-bugfix
description: How to tell a "bug report" backlog ticket describes new-feature work when the feature genuinely does not exist anywhere in the repo yet
metadata:
  type: project
---

Task 3713 read like a bug report ("Gantt chart: task bars must span from creation
date to end date, not all render as same-length line") but no Gantt/chart code
exists anywhere in jengo-live-meeting - confirmed via `git grep -il "gantt"` across
every branch/commit reachable from `origin/master` and `origin/develop`, plus a
full-tree case-insensitive grep of the current worktree. Voice-dictated backlog
items (the owner dictates in Dutch/English via speech-to-text, see CLAUDE.md's
Speech-to-Text Alias Resolution note) can phrase a DESIGN REQUIREMENT as if it
were a bug to avoid ("don't build it the naive way, where X happens") rather than
a report of code that currently does X. Before assuming a "bars render wrong"
ticket means broken code exists: grep the full git history (not just the current
branch - `origin/master` in this repo was 9 days and 73 files stale vs
`origin/develop`, the real trunk) for the feature name. Zero hits across all
history = treat as net-new feature work, and say so explicitly in the refined
spec's Technical notes so the implementing session doesn't waste time hunting for
a "regression" that was never there.

**Why:** Misreading a phrased-as-bug feature request as "find and fix the broken
code" sends the next TODO-dispatch session on a fruitless grep-and-diagnose loop
with no bug to find, burning a full session before it discovers the same "this
doesn't exist yet" conclusion.

**How to apply:** On any backlog ticket describing UI behavior as broken/wrong,
before drafting Problem/Solution: grep the feature's name (and close synonyms)
across the full git history of every long-lived branch, not just the checked-out
one. If genuinely zero hits, frame the refined spec as new-feature work, name the
existing data/infra that already fits (jengo-live-meeting's `extracted_item` table
already had both `created_at` and `due_date` columns waiting, and
`lib/due-dates.js` already parsed free-text due dates - a strong signal the
feature was anticipated but never built), and note in Technical notes that no
prior implementation was found so a reviewer doesn't discard the spec as
redundant with something that ships already.

See also [[jengo-live-meeting-board-6-workspace-app-not-just-meetings]] for the
broader context that this board's product has grown into a Notion-like workspace
(Calendar/Notes/People/Templates/Integrations/Settings/Ask Jengo), not just a
meeting transcription tool, which is why a Gantt/project-timeline feature request
on this board is plausible scope rather than a mis-filed ticket.
