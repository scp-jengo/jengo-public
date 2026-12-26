---
title: Filing the 4806 follow-ups (A-F -> tasks 4979-4989): check board names for an existing epic first, JengoWork ids are global, no deletes and no dependency links
source: task 4806 (JengoWork board 1), TODO session 2026-10-05, after the owner's comment asking for six follow-up tasks
type: pattern
date_integrated: 2026-10-05
tags: [jengowork, task-filing, repo-consolidation, osr, board-map, follow-up-tasks]
relevance_to_jengo: a "make new tasks for A..F" request on a finished research task is a filing job, not an implementation job; the traps are overlap with an existing epic, irreversible creates, and prose-only dependencies.
---

# What was filed (all `backlog`, verified by fresh GET)

| Letter | Task | Board | Subject |
|---|---|---|---|
| A | 4979 | 1 | run the repo inventory on a team member's, other developers', production machines (script needs `--root`/`--json` first) |
| B | 4980 | 1 | uniform structure for all Jengo repos (naming, owners, local layout, manifest) |
| C | 4981 | 1 | where/how to host all repos (owners/orgs, backups, build agents) |
| D | 4982-4987 | 1 | one migration task per client/team (six clients); hard-blocked on 4980+4981 |
| E | 4988 | 87 | central public (personal) + business edition repos, builds on the OSR epic |
| F | 4989 | 87 | consolidate information from all tenants/clients/projects/machines into the central repos; hard-blocked on 4988 + 4979 |

# Lessons

1. **Enumerate board names before filing anything that sounds like a new project.** `GET /api/v2/list/{1..95}` returns the board name for most ids up to 87 (some 404). Board 87 "Jengo Open Source Release" already holds OSR-01..18 (tasks 4926-4943: private distribution repo <github-org>/jengo, installer, Full-to-Public compile, publication gate 4943 = the owner only). the owner's item E ("central public + business repo with the latest installable clean Jengo") is that epic plus a business edition, so E was written as the *delta* to OSR and filed on board 87, not as a second pipeline.
2. **Task ids are global across boards; a board listing only shows its own tasks.** Duplicate check for "does this already exist" = list the board(s) by name AND probe the newest ids (`GET /task/{n}`, 404 = not created yet). Board 1 lists ~445 tasks over pages 0-4 (page size 100); read the JSON with `encoding='utf-8'` or Windows cp1252 crashes on page 2/4.
3. **Creates cannot be undone** (`DELETE /task/{id}` is 405 for agents). Validate before the first POST: all text ASCII (em-dashes mojibake on PUT, see [[jengowork-task-put-description-utf8-mojibake-task397]]), unique title per board (409 otherwise), no unresolved placeholders; keep a state file so a re-run cannot create twice. A description-only `PUT` afterwards (ASCII) is safe: it kept status `backlog` and did not mojibake, which let me swap internal letters (A, B, C) for real task ids after creation.
4. **JengoWork has no dependency links** (`dependencies: null` even on tasks that are blocked on a predecessor, e.g. 4968). Hard predecessors live in the description text ("HARD PREDECESSOR: ..."), which is what the dispatch prompts grep for. New tasks default to the ungated `backlog` lane and will be refined, not implemented, on first dispatch ([[jengo-agi-intake-creates-on-jengowork-todo-lane-422-backlog-default-3555]]).
5. **Per-client migration tasks belong on the internal board**, not on the client's own board: client team members may see their board, and a repo-transfer plan is not for them until the owner agreed. Repos owned by a client or a person must never be transferred/renamed/archived without that owner's written OK; default is manifest entry + mirror.

# Tenant -> repo map and board names

A measured map of client tenants to repos and a board id -> name list were compiled for the D tasks; they are client-specific and omitted here. Method: enumerate board names via the list endpoint, then match each tenant to the repos cloned on the dev server (projects folder + build agents).

# Side facts

- The analysis doc's own section 6 follow-ups 2-4 (manifest, sync-repos, cleanup) were NOT filed separately: B covers the manifest, the rest waits for the B/C decisions.
- the owner's A-F list was not treated as picking one of the analysis' options; B and C decide structure and hosting.
- Shared knowledge clone <jengo-root>\jengo-knowledge-private is 71 commits ahead / 176 behind remote main with other sessions' staged files, and `git remote -v` printed the dead embedded token again at the start of this session (8th recurrence, see [[jengo-knowledge-private-push-use-ssh-alias-when-embedded-token-stale]]); work was committed from a detached worktree on fetched remote main instead.

Related: [[jengo-repo-consolidation-analysis-4806-virtual-super-repo-recommendation]], [[repo-consolidation-4806-repo-count-is-mostly-worktrees-plus-empty-json-state-file-startup-bug]], [[review-doc-only-copy-job-cmp-every-copy-rerun-inventory-and-vault-credential-banner-trap-4806]].
