---
title: JengoKnowledge AI Context Registry (task 4866) refined to phase 1 - where it fits in JK, and four code facts any new user-scoped JK capability inherits
source: JengoWork task 4866 (backlog refinement), <github-org>/jengo-knowledge origin/develop fa7b1f2, jengo-agi Services/ProjectConfiguration.cs
type: pattern
date_integrated: 2026-10-04
tags: [jengoknowledge, refinement, context-registry, mcp, identity, scope-split]
relevance_to_jengo: the follow-up tickets 4867-4870 and the implementation of 4866 all start from these facts; also the next user-scoped (not project-scoped) JK feature
---

# Core Claims

Task 4866 asked for a generic per-user "AI Context Registry": pointers to a user's projects, boards,
repos, mail, calendars and sites, a permission-filtered resolver ("where should I look for X?") and
a compact agent bootstrap. It was a 9-slice epic (A-I). Refined 2026-10-04 to phase 1 only (slices
A model, B CRUD/MCP, D resolver, E bootstrap, the JK-project adapter from C, and a two-user
isolation test from I), value 34 / effort 21 / risk 40 / intent_confidence 64. Slices C-rest, F, G,
H became backlog follow-ups 4867 (Work/IAM/AGI adapters), 4868 (UI), 4869 (Meet/Mail/repo/calendar
adapters), 4870 (AGI + Assistant Gateway wiring). Original ticket text is comment 19157 on 4866.
Same shape as the TaskManager 4821 split (phase 1 refined, later phases created in backlog).

Four code facts verified against origin/develop (the local checkout was on a stale reconcile branch,
4 commits behind - read refs, not the working tree):

1. **No registry or context concept exists.** The only `bootstrap` hit is an existing admin setup route in
   `Program.cs` - an unrelated NAME COLLISION with
   the ticket's "agent bootstrap". New routes must live under `/api/context/*`; never touch the
   existing route.
2. **Bridged MCP tools force a `project_slug` argument.** `McpController.BuildMcpTools()` takes every
   `KnowledgeToolService.ToolDefinitions` entry and injects a REQUIRED `project_slug` into its schema
   ("one tool registry, two protocols"). A user-scoped, cross-project tool (the registry, anything
   that spans projects) must instead be a NATIVE tool appended after the bridge, like `list_projects`,
   `copy_document`, `share_with_team`. Putting it in KnowledgeToolService would give agents a
   meaningless required argument and also expose it to the in-app chat agent with a fake project.
3. **Caller identity has three faces and only two map to a user.** `AuthMiddleware` resolves `sess_`
   session tokens (a `User`) and `km_` API keys; a key has an optional `OwnerUserId`. A global or
   per-project key has NO user. `ProjectAccessService.Caller(ApiKeyId, UserId, OwnerUserId,
   IsGlobalAdmin)` is the single place that answers project scope (max over key/user/team rows;
   global admin = Owner). A user-keyed feature must return an explicit `no_user_context` for unowned
   keys, never fall back to an all-users or admin view. The stable IAM link is `User.OidcSub`; JK has
   no tenant concept, only Teams.
4. **jengo-agi already holds a project map.** `MonitoredProject` (49 projects) carries
   `JengoWorkListId`, `KnowledgeProjectSlug`, `GitHubRepoUrl`, `LocalFolderPath`, `Description`,
   `Category`. The registry must IMPORT that (follow-up 4867), not become a second hand-edited copy
   (see the memory note on a hand-edited project config entry being lost, task 3822).

# Implications for Jengo

- A permission-filtered resolver is only "live" if it calls `ProjectAccessService` per request. Do not
  materialize or cache visibility at registration time; the ticket's "revoking a membership changes
  the next call" criterion then holds for JK-project resources for free. Non-JK resources (boards,
  repos, mail) have no JK-evaluable permission, so the registry needs its own visibility field and a
  rule that "registered" never means "granted".
- Task-size lesson: the 2485-char description cap counts CRLF inflation (`len + newline count`).
  A phase-1 description for a 9-slice epic took four trim passes because it was drafted at full
  size first; draft against the cap from the start, push enumerations into the preserved-original
  comment and the follow-up tickets.
- Reading `skills/clickup-refinement.md` (718 KB, ~25k tokens per ~130 lines) with the Read tool
  fails or truncates; grep headings first, then read 60-80 line windows of Phase 1-4 only.

# Connections to Existing Knowledge

- [[jengoknowledge-ai-tool-only-capability-no-ui-pattern-4570]] - why the UI is its own ticket (4868)
  rather than silently omitted: JK keeps shipping REST/MCP-only capabilities.
- [[jengoknowledge-jk-platform-state-plus-board-n-list-id-convention-4398]] - board 75 = list 75.
- Task 4865 (Generic Knowledge Schema/Resolution architecture) is the complementary sibling: schemas
  say WHAT knowledge an app needs, the registry says WHERE it lives. Still `backlog`/DRAFT; no hard
  dependency either way.
