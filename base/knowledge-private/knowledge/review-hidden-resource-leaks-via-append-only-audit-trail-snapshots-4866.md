---
title: A per-resource "hidden from agents" flag is only as good as its side channels - the audit trail carried full snapshots of the hidden rows (JengoKnowledge Context Registry, PR #41)
source: JengoWork task 4866 (REVIEW), <github-org>/jengo-knowledge PR #41, ContextRegistryService.ListAuditAsync
type: pattern
date_integrated: 2026-10-04
tags: [review, jengoknowledge, context-registry, visibility, audit, information-leak, side-channel, mcp, security]
relevance_to_jengo: every future JK/TaskManager/AGI feature that adds a per-row visibility or permission flag AND an append-only history table will hit this; it is a 10-minute probe at review time
---

# Core Claims

1. The Context Registry has `visibility = owner_session_only` ("hidden from API keys / agents"). The
   implementer enforced it in every READ path they thought of - list, resolve, bootstrap, route list, get,
   update - and tested exactly those (`Session_only_resources_are_invisible_to_agent_keys...`). The append-only
   `ContextAudits` table, written on every create/update/disable/route change with full before/after JSON
   snapshots, was filtered only by `OwnerUserId`. Result: the SAME agent key that got an empty list from
   the resource list could call the audit endpoint or the equivalent MCP tool and read the
   hidden resource's metadata. Confirmed live
   with a 40-line probe before touching any code.
2. The docs said "Hidden resources are omitted outright: no placeholder, no count" - a claim about the whole
   registry that was only true of the paths someone remembered to filter.
3. Fix was 6 lines: for key callers, drop audit rows whose `ResourceId` belongs to a session-only resource,
   inside the SQL query (before `Take`, so the limit still applies). The owner's login session still sees the
   whole trail (audit stays append-only, nothing deleted - required by the ticket).

## The review move (cheap, repeatable)

When a diff adds a visibility/permission flag on rows:
1. List EVERY table that stores a copy of those rows or a snapshot of them: audit/history/versions/events,
   search indexes, caches, export endpoints, notification payloads, "recent changes" tools.
2. For each, ask "does its reader apply the same flag?" - grep the reader, do not infer from the table name.
3. Probe live as the LOWER-trust caller: create a row with a distinctive marker word (`HIDDENTITLE`), then call
   every read endpoint/tool as the hidden-from caller and grep the JSON for the marker. One loop covers all
   channels, including MCP tools that have no REST twin.
4. Write the regression test so it fails without the fix (flip the guard to `false &&`, run, restore).

Same family as the "state-enabling" and "parallel-implementation-path-ungated" review checks: the new gate is
correct where it was applied; the gap is a path the author did not think of as a read path.

## Also seen in this review (non-blocking, left for 4868)

* A create response serialises `createdAt` with a trailing `Z` (in-memory UTC) but later reads from SQLite do not
  (kind Unspecified) - normalise to UTC before a UI consumes it.
* Text-only (title/purpose) matches are never flagged ambiguous, so two equal-authority resources matched only
  by title text come back as `status: unique` with two matches.
* A genuine old-schema boot (drop the four new tables from a DB that has users, restart) is the right test for
  a CREATE-IF-NOT-EXISTS self-heal; the e2e script itself is not re-runnable on the same DB (project slug exists).

## Connections

* [[jengoknowledge-context-registry-4866-phase1-built-shared-dbcontext-batched-mcp-half-edit-pitfall]] - the
  implementer's own pitfall doc for the same PR.
* [[jengoknowledge-context-registry-4866-refined-phase1-mcp-bridge-forces-project-slug]] - the refined scope.
