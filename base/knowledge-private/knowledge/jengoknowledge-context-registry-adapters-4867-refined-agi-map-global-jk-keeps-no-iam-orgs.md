---
title: JengoKnowledge Context Registry adapters (task 4867) refined - the AGI project map is global and auth-gated, and JK holds no IAM organizations
source: JengoWork task 4867 (backlog refinement), <github-org>/jengo-knowledge origin/develop fa7b1f2, jengo-agi Program.cs/ProjectConfiguration.cs
type: pattern
date_integrated: 2026-10-04
tags: [jengoknowledge, refinement, context-registry, adapters, iam, jengo-agi]
relevance_to_jengo: the implementer of 4867/4869 starts from these data-source facts
---

# Core Claims
1. Refined to value 13 / effort 13 / risk 25 / intent_confidence 55; hard predecessor 4866 (still refined, no code).
2. The Jengo AGI project map (`GET /api/projects`, MonitoredProject: KnowledgeProjectSlug, GitHubRepoUrl, JengoWorkListId, LocalFolderPath) is GLOBAL (all projects, not per user) and sits behind AGI auth. An adapter needs a server-configured credential and must filter by what the user can already see in JK (match KnowledgeProjectSlug against their memberships), or it leaks the whole map. LocalFolderPath is a server path: never propose it.
3. The deterministic ownership link already exists: `Projects.BoardPublicId` on each JK project points at its Jengo Work board. That is the only link treated as canonical; repo URLs stay unconfirmed proposals.
4. JK keeps only sub, email, name, preferred username and roles from the IAM id_token (`OidcClaims`). There is no organization/tenant data, so an IAM adapter can only fill identity today; organizations need IAM to expose them first. No verified way for JK to read which other Jengo Work boards a user can access either, so those are not proposed.

# Implications for Jengo
Check what the source system actually exposes to the consuming service before promising an adapter: ticket text assumed IAM memberships and per-user boards that the code cannot reach. Narrow the spec and flag it as low-confidence rather than silently assuming a source.

# Connections
[[jengoknowledge-context-registry-4866-refined-phase1-mcp-bridge-forces-project-slug]], [[jengoknowledge-context-registry-ui-4868-refined-local-users-have-no-oidcsub-no-frontend-test-runner]]
