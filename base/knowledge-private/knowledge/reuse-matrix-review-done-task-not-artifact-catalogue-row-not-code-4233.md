---
title: Reviewing a reuse-matrix document - a done tracker task is not an artifact at the cited path, and a catalogue row is not code
date: 2026-10-10
category: code-review
status: active
---

## Context

Review of JDL-00 (#4233, Jengo Application Builder: architecture, reuse matrix, implementation proposal). Docs-only deliverable in jengo-knowledge-private, no PR. The second pass was structurally complete (six systems, 37 seeds, 114 cited task ids) and a bundled script confirmed ids resolve and seed coverage is 37/37. Roughly 30 independent spot checks against code and live tasks then held, except two statements about jengo-components. Both sat under verdicts ("Use", "EXTEND") that rest on them.

## The traps

1. **A tracker task in `done` is not proof that its artifact exists where the document cites it.** #712 (react-vite-dotnet starter) is `done`, and the doc named `starters/react-vite-dotnet` in jengo-components as the Studio shell. That folder never existed on `main`; #712 shipped as the separate template repo `<github-org>/jengo-starter` (.NET 9, frontend = `App.tsx` + `main.tsx`, no routing or app shell). jengo-components' own `AGENT_PROGRESS.md` (task 3521) says "task 712's output still doesn't exist on main", and `scaffold.ps1` plus the README still list the type, so a grep of those finds the name and looks like confirmation. The general lesson already exists in [[git-fetch-dead-<github-org>-token-silently-serves-stale-cached-ref-3521]] and [[jengo-components-starter-template-tier-fans-in-multiple-predecessors-712]]; the author did not grep knowledge for the task id.
2. **`COMPONENTS.md` rows come in two shapes.** `(this repo: react/...)` or `**in repo:**` means code is there. A bare source path in another project (`client-manager/.../ResponsiveTable.tsx`) is a catalogue pointer to code that still has to be extracted. Four of the eight "primitives" the matrix called jengo-components React primitives (`useAutoSave`, `FilterPills`, `ResponsiveTable`, `BulkEditModal`) were pointers.
3. **A consistency script proves the document agrees with itself and the tracker, not with the code.** Ids resolving and counts adding up say nothing about whether the cited folder exists.
4. **Local worktrees of a repo are not the repo.** `jengo-components-NNN` worktrees are old task checkouts (one is not even a git repository, none has the later folders). Read the default branch through a fresh `git clone --depth 1`. In this session both the origin-embedded token and the `gh` keyring tokens were dead; `user@example.com<github-org>:<github-org>/<repo>.git` (the SSH alias) worked for clone, ls-remote, fetch and push.
5. **"Take the shape" needs the failure semantics checked too.** The doc recommended the #4566 condition tree as the shape of JDL `when`. `PolicyConditionEvaluator` returns pass for an empty tree (the claim) but also for unknown node types and malformed JSON (fail open), and its node types differ from the names in the doc. Fine for lane policies, wrong for permission conditions.

## Review checklist for reuse / reconciliation documents

- For every Use/Extend row that names a file or folder: `git ls-tree` on the default branch of a fresh shallow clone.
- For every `done` task cited as a foundation: grep `knowledge/` for the task id, then confirm where its output actually went.
- Read the catalogue shape (in-repo vs pointer) before accepting a "primitive exists" claim.
- When a doc says a starter/shell "includes X", count the files that implement X.
- When a doc borrows a rule from another system, read that system's behaviour on bad input, not only its happy path.
- Sample claims across every system, not only the ones the author flagged; here 2 of about 30 were wrong, so the rest of an unsampled document carries a similar residual.

## Disposition

Two small mechanical factual corrections in a docs deliverable were fixed by the reviewer in the same session (commit a144ddc0 on knowledge main, corrections listed at the end of PROPOSAL.md, attachments re-uploaded as v2) rather than bounced to todo; no verdict, phase or decision changed. Task approved to testing, review_confidence 78. The review by the owner (D1-D4) is the remaining gate; the seeds sit in planned/someday from the 29 Sep triage.

## Gotcha found while writing this up

The append-only logs in this repo (events/*.jsonl, insights/insights.jsonl, logs/reflection.log.md) contain a handful of CRLF lines written by other Windows sessions. Appending with Python text mode (`read_text` then `write_text(newline="\n")`) normalizes those to LF and shows up as 7-19 changed lines per file. Append bytes (`open(path, "ab")`) or restore the original bytes and add only the new line; check `git diff --stat` for deletions before pushing a wrap-up commit.