---
title: A comment claiming "draft ready at <path>" can be describing a file that was never committed to any repo
source: JengoWork task 1154 (Jengo Cloud Workspace, board 31), 2026-09-09
type: pattern
date_integrated: 2026-09-09
tags: [jengowork, jengo-cloud-workspace, promised-but-not-delivered, dossier-convention]
relevance_to_jengo: extends the existing "deferred-scope follow-up must be filed, not just promised" family of findings to artifacts, not just follow-up tasks
---

# Claimed artifact never committed anywhere

## Core Claims

1. A prior session's ClickUp/JengoWork comment can state a file was created ("Concept-mail
   KLAAR: jengo-knowledge-private/drafts/...") when that file was never actually `git add`ed/
   committed to ANY repo on this host — not even as an untracked file left on disk.
2. `git log --all -- <path>` returning nothing is not ambiguous: combined with a filesystem-wide
   `find` turning up nothing either, it proves the artifact never persisted past whatever
   ephemeral state the writing session held it in (in-context only, or written to a path that
   was later cleaned/lost before a commit).
3. This is a sibling failure mode to the already-documented "DEFERRED-SCOPE FOLLOW-UP MUST BE
   FILED, NOT JUST PROMISED" pattern (a promised ClickUp follow-up task that never gets created)
   — except here the promise is about a FILE, not a task, so there's no ClickUp API to double-check
   against; only git history and a real filesystem search settle it.
4. On this task, the same repo (`jengo-knowledge-private`) already had a documented canonical
   location for this exact project's dossier (`proposals/2026-09-jengo-cloud-workspace/`, per
   `jengo-cloud-workspace/docs/ARCHITECTURE.md` §6) — a `drafts/` path outside that convention was
   never going to be discoverable by a later session even if it HAD been committed.

## Key Concepts

- **Claimed-artifact drift**: the gap between "a session's own narration of what it did" and
  "what actually landed in a durably-readable store." ClickUp comments, PR bodies, and
  AGENT_PROGRESS.md entries are all narration; only `git log`/`git show`/a live filesystem read
  is ground truth.
- **Canonical dossier directory**: a project can pre-declare (in its own docs, e.g.
  `ARCHITECTURE.md` §6 here) exactly where all decision/proposal artifacts must live. Writing a
  one-off artifact outside that directory (e.g. a scratch `drafts/` folder) makes it invisible to
  every convention-following later search, even on a successful commit.

## Implications for Jengo

- Before trusting "already drafted at `<path>`" from an old comment, verify with BOTH
  `git log --all --oneline -- <path>` in the cited repo AND a filesystem-wide `find`/`Glob` across
  `/c/projects` for the filename — a single-repo git-log check is not enough if the citing comment
  didn't specify which repo.
- When recreating a lost artifact, put it in the project's own declared canonical location (check
  `ARCHITECTURE.md`/`README.md` for a "dossier"/"canonical" pointer first), not wherever the lost
  original claimed to be.
- This did not block the task: the underlying content (the commercial scenario) was independently
  and more reliably sourced from `docs/feasibility.md` — a file that WAS actually committed and
  cross-referenced by three other documents. Prefer reconstructing from a committed source-of-truth
  over trying to reverse-engineer a lost draft's exact wording.

## Connections to Existing Knowledge

[[non-code-pricing-document-task-playwright-pdf-native-attachment-1166]] — same session-day sibling
task on the same project; reused its Playwright-PDF-generation + PyMuPDF-verification +
`POST /api/items/{taskId}/attachments` technique unchanged for a second, different business-document
deliverable (a concept sales email instead of a pricing one-pager), confirming the technique
generalizes to any "produce a document, attach it, needs-input for human sign-off" task shape.

## Actionable Takeaways

- Add a one-line habit: whenever a comment cites a specific file path as evidence work was done,
  spend one cheap `git log --all -- <path>` (not just a `Read`/`ls`) before building on it.
- Canonical-dossier-directory projects (this one, and likely others following the same
  `ARCHITECTURE.md` §N "dossier-afspraak" convention) should be treated as the recovery target
  whenever a cited artifact turns out to be missing.
