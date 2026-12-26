---
title: Feature-research batch tickets carry implicit functional dependencies their own body text never states
source: Task 869efntd7 refinement session, 2026-08-08
type: pattern
date_integrated: 2026-08-08
tags: [clickup-refinement, password-manager, infisical-parity]
relevance_to_jengo: clickup-refinement.md already covers audit-batch tickets that explicitly cross-reference siblings (a "Follow-up tasks" table in a shared FINDING.md). This is the un-cross-referenced case.
---

# Feature-research batch tickets carry implicit functional dependencies their own body text never states

## Core Claims

1. Ten tickets were filed at once on the Password Manager list, all tagged `infisical-parity`, all sourced from "Infisical feature research 2026-08-08 (Jengo)" — a batch, like the security-audit batches in [[refinement-security-audit-batch-follow-up-tasks-pattern]]. Unlike that case, none of the ten ticket bodies mention any other ticket ID. There is no shared report to read for cross-references.
2. Task 869efntd7 ("Rotation workflow") states its own Done-when as "rotating it updates version history" — but the credential model (`Models/Credential.cs`) has no version-history mechanism at all, and building one is the entire scope of a *separate* sibling ticket, 869efntax ("Credential versioning with history and restore"), also sitting in `backlog`. Refining 869efntd7 in isolation (reading only its own body) would miss this and let an implementer build a second, incompatible history store, or silently scope-cut the "version history" acceptance criterion without saying so.
3. The dependency was found by querying the *list*, not the ticket: `GET /list/{id}/task?tags[]=infisical-parity` returned all ten siblings' titles in one call — cheap, and the only way to see it since nothing in 869efntd7's own text names 869efntax.

## Key Concepts

- **Un-cross-referenced batch:** a set of tickets created together (same tag, same source line, same timestamp) whose authors did not manually link them to each other, unlike an audit's explicit "Follow-up tasks" table.
- **Detection is at the list level, not the task level:** a same-tag list query surfaces the batch; nothing in an individual ticket body will.

## Implications for Jengo

- When a ticket's `description` cites a batch source line ("Source: <research/audit/spec> ... (Jengo)" or similar) and shares a tag with other list tasks, query the list for that tag before finalizing Done-when / Technical notes — even if the ticket's own text makes no mention of siblings. Absence of an explicit cross-reference in the body is not evidence the ticket is scoped independently.
- If a Done-when criterion names a capability (e.g. "version history", "notification delivery", "audit trail") that isn't yet built in the codebase, check whether a sibling ticket's *entire scope* is building exactly that capability before assuming this ticket must build it itself. Note the dependency in Technical notes so the eventual implementer sequences correctly, rather than silently duplicating or silently dropping the criterion.
- This does not rise to a `needs input` human-confirmation gate (per the standard refinement rule) — it's a normal sequencing note between two backlog items on the same board, resolvable by whoever picks up the ticket checking the sibling's status at implementation time.

## Connections to Existing Knowledge

- Sibling pattern, explicit-cross-reference case: [[refinement-security-audit-batch-follow-up-tasks-pattern]] (security-audit batches DO name their siblings, via a shared FINDING.md table).

## Actionable Takeaways

- On any future batch-sourced ticket (shared tag + shared "Source: ... research/audit" line), always run one `list/{id}/task?tags[]=<tag>` query during refinement, even when the ticket text itself gives no indication other tickets exist.
