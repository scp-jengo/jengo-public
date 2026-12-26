---
title: JengoKnowledge repeatedly ships a capability as an AI-chat-tool-only method, with no REST/UI surface at all
source: JengoWork task 4570 (refinement), <github-org>/jengo-knowledge
type: pattern
date_integrated: 2026-09-29
tags: [jengoknowledge, refinement, ai-tool-parity, false-premise-check]
relevance_to_jengo: this is the SECOND same-day confirmed instance on this repo (task 4397's EntityEvents, task 4570's version history/diff) - worth checking proactively on every future JengoKnowledge backlog ticket, not re-discovering per-ticket
---

# Core Claim

JengoKnowledge's architecture has a real, well-built AI-tool layer (`KnowledgeToolService.cs`,
invoked by the in-app chat assistant via LLM tool-calling) that frequently implements a full,
tested capability — CRUD, versioning, diffing, rollback — with NO corresponding REST controller
route and NO frontend UI ever calling it. Twice in one day, refining a "add X" backlog ticket
on this repo turned out to be wrong at the premise level: X already existed, fully built and
tested, just unreachable by a human using the web app directly.

Confirmed instances:
1. **Task 4397** ("add provenance chain tab"): the read side existed (PR #21), but nothing
   could ever CREATE an EntityEvent through the UI — though `KnowledgeToolService.CreateEntityEvent`/
   `UpdateEntityEvent`/`DeleteEntityEvent` already let the AI chat assistant do exactly that.
2. **Task 4570** ("add version history and diff view for documents"): `FileVersion` tracking
   (never-overwrite, every edit creates a new row), `list_document_versions`, `read_document_version`,
   `diff_document_versions` (a working `UnifiedDiff` helper with added/removed line counts, CRLF-aware),
   and `rollback_document` all already exist and are already exercised by the AI chat tool
   (comment: `// ── Version history, diffs and rollback (JengoWork 4125) ──`, i.e. a PRIOR task
   already built all of this) — but only `list` has a REST route (`GET .../files/{id}/versions`,
   `FilesController.cs`), and even that route's frontend wrapper (`getFileVersions` in `api.ts`)
   is never called from any page. Reading a version's content, diffing two versions, and rollback
   have no REST route at all.
3. **Task 3080** ("team wiki", 2026-09-30) - a variant: the backend IS on REST (`WikiController`,
   `api/projects/{slug}/wiki`, live on prod, plus MCP tools, from task 4287 / PR #19) but the frontend has
   no wiki screen at all (`git grep -i wiki origin/develop -- frontend/src` is empty), although 4287's own
   spec listed the sidebar/tree UI. So the gap is "backend + MCP shipped, UI never built". Detail:
   [[team-wiki-tool-choice-jengoknowledge-wiki-backend-live-no-ui-host-cant-run-php-docker-wikis-3080]].

# Implications for Jengo

Before drafting a Problem/Solution spec for ANY JengoKnowledge ticket that reads as "add
capability X" (versioning, provenance/history, relationships, anything that sounds like a
git-like or audit-like feature): grep `JengoKnowledge.API/Services/KnowledgeToolService.cs` for
the domain noun FIRST — a private method already implementing it, cited in a code comment
referencing an earlier JengoWork task number, is common. If found:
- Reframe the Problem/Solution around "expose an existing, already-tested capability to the
  UI," not "add the capability."
- Effort estimates are usually LOWER than the ticket's own framing implies — the hard
  algorithmic/data-model part is already done; what's missing is a thin REST wrapper (often a
  near-verbatim port of the existing private method's body into a public Controller action)
  plus the frontend list/detail/diff UI.
- Check whether a REST route AND a frontend wrapper function already exist for the READ-ONLY
  half (list/read) even when the mutating half doesn't — this repo's convention seems to be
  "read routes get built opportunistically, write/diff/rollback routes lag behind or never
  arrive." `git grep` the frontend `api.ts` for a wrapper function matching the domain noun; a
  defined-but-uncalled wrapper (zero hits when grepping page components for its name) is the
  single fastest tell that the read side exists but nothing surfaces it.

# Connections to Existing Knowledge

- Same underlying shape as the general false-premise / "ticket under-assumes what already
  exists" checks in `jengo-system-private/skills/clickup-refinement.md` (Phase 2's EAV-storage
  pitfall and the "feature already built, narrow to connective-tissue gap" pattern) — this doc
  narrows that general check to a JengoKnowledge-specific, now twice-confirmed source: the
  AI-tool layer, not just "some other part of the codebase."
- See also `jengoknowledge-jk-platform-state-plus-board-n-list-id-convention-4398.md` and
  `jengoknowledge-headless-verify-recipe-plus-urls-env-var-gotcha-4397.md` for other
  repo-specific JengoKnowledge conventions from the same board.
