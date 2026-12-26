---
title: jengo-components COMPONENTS.md Source column is inconsistent about pointing at the extracted copy vs. the original production file
source: JengoWork task 688 (SecretStore extraction), 2026-09-03
type: pattern
date_integrated: 2026-09-03
tags: [jengo-components, extraction-cluster, components-md, catalog]
relevance_to_jengo: Every sibling extraction task in the ~20-task jengo-components cluster (677-724 range) edits or reads COMPONENTS.md's Source column; whether that column should point at the original production repo or the new dotnet/<category>/ path is not settled convention.
---

# jengo-components COMPONENTS.md Source column is inconsistent after extraction

## Core Claim

After a component is extracted, its COMPONENTS.md row's Source column does not consistently get
rewritten to the new in-repo path. Confirmed on task 688 (SecretStore, dotnet/consent/): sibling
rows already extracted by earlier tasks — BasicAuthMiddleware (task 684, `dotnet/auth/`) and
TaskIntakeService (task 685, `dotnet/agents/`) — both still cite their *original* production
source (`jengo-agi/BasicAuthMiddleware.cs`, `jengo-agi/Services/TaskIntakeService.cs`) in
COMPONENTS.md as of 2026-09-03, not the extracted path. Task 688's own Done-when list explicitly
required "COMPONENTS.md's dotnet/consent row updated to the new path," so this session updated
SecretStore's row to `dotnet/consent/SecretStore.cs (extracted from jengo-desktop/...)` — creating
a genuine inconsistency: some rows in the same table now point at the extracted copy, others still
point at the pre-extraction original.

## Implications for Jengo

- Don't trust COMPONENTS.md's Source column as reliable evidence of *where the current, canonical
  copy lives* — a row citing a production-repo path doesn't mean extraction hasn't happened; check
  `dotnet/<category>/` directly (per `jengo-components-extraction-first-task-conventions-679.md`'s
  point 1, which already established you can't trust the *quality* rating either).
- When a task's own Done-when list explicitly asks for the row to be updated, honor that
  explicit AC over precedent — don't skip the update just because sibling rows weren't updated.
- Consider filing a small consolidation follow-up task (out of scope for any single extraction
  task) to sweep already-extracted rows and update their Source columns uniformly, once enough of
  the cluster has landed that the inconsistency starts causing real confusion for reviewers.

## Connections to Existing Knowledge

- Extends `jengo-components-extraction-first-task-conventions-679.md` (same "catalog doc lags
  reality" theme, this time on the Source column specifically rather than the quality rating or
  folder existence).

## Actionable Takeaways

- Future extraction tasks: always re-check the task's own Done-when list for an explicit
  "COMPONENTS.md updated to new path" requirement rather than assuming sibling precedent tells you
  whether to update it.

## Update 2026-09-06 (task 698, review session) — the SAME source file can have TWO independent
rows in different category sections; updating one doesn't update the other

Found while reviewing PR #38 (deploy-wordpress.py extraction): COMPONENTS.md lists
`a client-platform/deploy-wordpress.py` in **two separate category sections** —
`## dotnet/deployment` (row: "Python WordPress Deploy") and `## scripts/py` (row:
"deploy-wordpress.py") — because the same script is simultaneously a deployment-mechanism
example and a raw Python-script catalog entry. PR #38 correctly rewrote the `dotnet/deployment`
row to `(this repo: scripts/py/deploy-wordpress.py, task 698)` but left the `scripts/py` row
completely untouched — still citing only the pre-extraction `a client-platform` path, and still
describing it as "paramiko SSH + FTP" (a description the PR's own scope-correction had just
proven wrong: the real script never used paramiko/SSH at all). Since git diff shows this second
row as an unmodified, non-conflicting line, it's invisible to both the PR author and a
diff-only review — only a whole-file grep for the original filename catches it. Fixed
in-session as part of the merge (not sent back to todo — a one-line doc completeness gap, not a
functional defect).

**Updated takeaway:** when reviewing (or implementing) a jengo-components extraction PR, grep
the WHOLE COMPONENTS.md for the ORIGINAL source filename (not just the section the task names)
before considering "COMPONENTS.md updated to new path" satisfied — a script cataloged under more
than one category heading is a repeat risk given how many overlapping sections this file has
(deployment mechanisms, scripts/ps, scripts/py, per-language folders all cross-list some of the
same source scripts).
