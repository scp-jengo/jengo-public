---
title: Audit-report-generated tickets carry an exact companion-task-ID table — check it before guessing
date: 2026-08-01
task: 869ecnnyb (a client-platform, security audit follow-up)
category: refinement-pattern
status: active
---

## Pattern

When a Critical/High security-audit finding spawns its own ClickUp follow-up ticket (per `clickup-refinement.md`'s audit-quality fast path), the ticket body typically references "companion" or "related" findings in prose ("see the companion stored-XSS and iframe findings") without linking task IDs. The audit report that generated the whole batch (linked in the ticket body, e.g. `docs/audits/<audit-task-id>-security-audit/FINDING.md`) almost always ends with a **Follow-up tasks** table mapping every finding ID (C1, C2, H1, H2...) to its exact ClickUp task ID — filed in the same session, same list.

## Why this matters

Without checking that table, a refining agent either (a) writes a vague "see companion findings from the same audit" with no linkable ID, or (b) guesses at task IDs by proximity in the ID sequence — error-prone since ClickUp task IDs aren't guaranteed sequential per-finding-order. Reading the table once resolves every companion reference in the batch exactly, and costs one `git show <ref>:<audit-report-path>` read.

## Applied

A High-severity audit follow-up ticket referenced "companion findings" with no IDs. Reading the audit's `FINDING.md` Follow-up tasks table resolved them precisely: each companion finding (H1, H3, H4) mapped to its own task ID. All three were named explicitly, with links, in the refined Technical notes — instead of an unlinkable "see companion findings" phrase.

## Reuse

Any refinement task whose body says "see companion/related finding(s)" or "found by security audit `<id>`" without an explicit task ID: before drafting Technical notes, fetch the audit report file at `origin/<branch>` and check for a Follow-up tasks (or equivalent) table before writing vague cross-references or guessing IDs. Generalizes beyond security audits to any batch-generated ticket set that traces back to one source document with a task-ID mapping table.
