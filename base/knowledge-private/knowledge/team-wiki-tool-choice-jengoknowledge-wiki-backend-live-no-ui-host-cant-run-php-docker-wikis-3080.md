---
title: Team wiki (task 3080) - JengoKnowledge already has a live wiki backend but no wiki UI; this host cannot cheaply run BookStack/Outline
source: JengoWork task 3080 (board 40, refinement, 2026-09-30)
type: decision-record
date_integrated: 2026-09-30
tags: [jengoknowledge, wiki, tool-choice, refinement, dev-server, rule-23]
relevance_to_jengo: any future "set up a wiki / knowledge base / docs site" ticket - check what JengoKnowledge already ships and what this host can actually run BEFORE listing Notion/Outline/BookStack as options
---

# Core claim

Task 3080 ("internal team wiki") listed Notion / Outline / GitHub Wiki. the owner answered
"self hosted or even self developed, we want full control". The answer was already sitting on
this server: **JengoKnowledge (knowledge.a client project.com, <github-org>/jengo-knowledge) has a wiki
subsystem** - and the refinement chose it instead of installing a new product.

## Verified facts (2026-09-30)

- `WikiController` (`api/projects/{slug}/wiki`: list, get, PUT upsert with `parentSlug`, publish,
  generate, preview-diff, regenerate-stale, export, delete) + `WikiPage` model (Draft/Published/Stale,
  `ManuallyEdited` guard, provenance JSON, version) shipped by task 4287 / PR #19, plus MCP wiki tools.
  LIVE on prod: unauthenticated GET returns 401 `application/problem+json`, while a bogus route returns the SPA
  (200 text/html) - the content-type contrast is what proves the route is registered.
- **No wiki UI**: `git grep -i wiki origin/develop -- frontend/src` is empty. Task 4287's own spec asked for a
  sidebar/tree/breadcrumbs UI; only backend + MCP were delivered. Same "AI/MCP-only, no UI" pattern as
  [[jengoknowledge-ai-tool-only-capability-no-ui-pattern-4570]] (third instance).
- Task 4474 (deliverables wiki, refined) independently says "JengoKnowledge is the natural base ... do not start a
  second wiki". Two wiki tickets, one missing screen: build it once.
- JK auth is a Bearer token in localStorage, no cookies -> a plain `<video src>` cannot authenticate; use fetch -> blob URL.
- JK already has IAM OIDC login, per-project roles (Read/Write/Admin/Owner), teams, e-mail invites (SMTP live), audit log.

## Why not the off-the-shelf options on THIS host

- Docker CLI is installed but `com.docker.service` is Stopped/Manual (Windows Server, no Linux containers) -> Outline is out;
  it also mandates SSO (no local accounts) and is BSL-licensed, which sits badly with "full control".
- BookStack (PHP/MariaDB): IIS role `Web-CGI` is only *Available* (not installed); the CLI PHP 8.5.6 has no
  gd / fileinfo / pdo_mysql / zip loaded; Laravel support for PHP 8.5 unverified. Feasible but fiddly.
- Every existing app here is Node/.NET behind IIS ARR (NSSM or scheduled task). A PHP or container stack is a new operating pattern.

## Guard-rail worth remembering: Rule 23 vs board 40

Rule 23 / `TEAM_TASKS_NO_AI_BOARD.md` forbid agents from refining tasks on ClickUp list `901219712780`
("Team Tasks (no AI)"). That board was migrated to JengoWork **board 40 ("Company Tasks")** on 2026-09-06 (task 2194),
and agents ARE dispatched to board 40 (this task, plus earlier refinement + the owner answering in-thread). The rule text
names only the old ClickUp list ID, so it does not say whether board 40 as a whole is still human-only. Treated 3080 as
agent work (agent-created, agent-refined earlier, the owner directing it in comments). If the owner wants board 40 partly
off-limits, the rule needs the new ID and a per-task marker.

## How to apply

1. Wiki/docs/knowledge-base ticket -> first `git grep` the JengoKnowledge repo and probe the live route (401 vs SPA 200).
2. Only list an off-the-shelf tool as an option after checking runtimes on the target host (`Get-Service` for Docker,
   `php -m`, `Get-WindowsFeature Web-CGI`).
3. Do not let JK's invite e-mails go out on their own: inviting team members is a communication decision for the owner (Rule 27 spirit).
