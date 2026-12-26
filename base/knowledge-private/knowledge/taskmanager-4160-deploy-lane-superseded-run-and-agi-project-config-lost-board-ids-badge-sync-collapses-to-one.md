---
title: 4160 deploy-lane dispatch after a human move, and the jengo-agi project config that lost its board ids (so the synced badge collapsed to one board)
source: JengoWork task 4160 (TaskManager board 3), deploy backlog handler session 2026-10-21
type: discovery
date_integrated: 2026-10-21
tags: [taskmanager, jengo-agi, agi-monitored, project-configuration, deploy-lane, acceptance, single-source-of-truth]
relevance_to_jengo: once a badge is synced from a source of truth, damage to the source shows up on the board list as if it were a sync bug; check the source before blaming the sync
---

# 4160: deploy lane had nothing to do; the source of truth it mirrors had been emptied

## Core claims

1. The dispatch (`testing ready -> deploy backlog`, 08:29:58Z) was already moot: `GET /api/items/4160/handler-runs` showed run 254 `superseded` ("task moved to 'deployed' by the owner without a handler outcome"), and the task sat at `acceptance` four seconds after entering the lane. Live TaskManager was v755 (sha 02c2037) against `merged_in_version` 472. Same pattern as the earlier superseded deploy-lane cases (4350, 4011, 4362, 5262, 4978): read `handler-runs` + `/activity` first, deploy nothing, move nothing, comment once.
2. The badge feature itself works and was faithfully mirroring a broken source. `GET /api/boards` showed `agiMonitored` on 1 board; `GET localhost:8199/api/projects` showed exactly 1 project with a `jengoWorkListId` (Jengo Desktop, board 11). Zero mismatches by the filter enabled + JengoWorkListId + UsesJengoWork, but the picture on the board list was 1 badge instead of the ~20 synced in late September.
3. Cause is upstream of the sync: `C:\deployed\jengo-agi\project-configuration.json` was rewritten 2026-10-21 08:01 UTC (file mtime 10:01 local, host is UTC+2) and holds 29 projects with 1 board id. The 2026-09-20 backup (`project-configuration.json.bak-mm-20260920`) has 51 entries with board ids. Not touched this session. Related prior finding: a hand edit of that file is lost when the running service re-saves its in-memory copy (task 3822); register via `POST /api/projects`.
4. Side signal: 34 boards carried `agiSyncError = "jengo-agi returned HTTP 401"` (and 20 `agiNotReporting`), i.e. TaskManager's calls into jengo-agi (the later reconciler, task 5176 era) were being answered 401 at the same time.
5. Dispatch to board 3 still works with no JengoWork board ids in the AGI config, because state-handler lanes push to jengo-agi instead of being polled. So an empty poll set does not show up as "no work arrives", only as missing badges.

## How to apply

- Quick mismatch check (read-only): load both JSON lists, `polled = {p.jengoWorkListId for p in projects if p.enabled and p.jengoWorkListId and p.usesJengoWork}`, `marked = {b.id for b in boards if b.agiMonitored}`; compare as strings. Also compare project count with the newest `.bak-*` of the config before concluding the source is healthy.
- If the board ids are gone, do not hand-edit the file while the service runs; re-register with `POST http://localhost:8199/api/projects` (loopback) and read back with `GET /api/projects`. The next 15-minute sync restores the badges. Register only on the owner's go-ahead: enabling a project makes every todo/backlog task on its board dispatchable.
- Outcome went to the task as a comment (31339) with a TL;DR; task not moved (already `acceptance`, human lane), no scores written.

Related: [[taskmanager-agi-monitored-badge-drift-push-sync-spec-4160]], [[jengo-agi-project-registration-hand-edit-lost-use-post-api-projects-plus-zero-code-audit-3822]], [[jengowork-handler-run-correlation-id-never-reaches-session-statehandler-envelope-mismatch-5958]].
