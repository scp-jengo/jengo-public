---
title: TaskManager 5256 - a task whose first half shipped (PR #303) came back to backlog with a bigger design; what exists on both sides of the JengoKnowledge link
source: JengoWork task 5256 BACKLOG dispatch (board 3), 2026-10-14
type: discovery
date_integrated: 2026-10-14
tags: [taskmanager, jengoknowledge, definition-of-ready, definition-of-done, refinement, intentional-rescope, cache]
relevance_to_jengo: Gives the implementer of 5256 (and of 5257/5433) a verified map of the TaskManager and JengoKnowledge pieces, and shows how to refine a task whose original scope is already merged.
---

# 5256 - re-scoped after PR #303, now refined (value 8, effort 3 -> 13, urgency 5, risk 40, intent 74)

## What happened
5256 ("auto-create DoR when a board is created") had its first scope merged in PR #303 (2026-10-11):
default DoR/DoD rows seeded as DB rows at board creation + the Refine block (5255). The review found
two spec items missing (documents in JengoKnowledge, prompt to the owner); the owner answered that
JengoKnowledge must be the source of truth, TaskManager only a read-only auto-invalidating cache,
plus a non-invasive notice on creation. Jengo posted five default choices and asked for 'go'; no
reply was recorded, and the task was back in `backlog` at dispatch time (date_updated one minute
before the dispatch, cause unknown). Handled as the INTENTIONAL RE-SCOPE branch of the live-status
guard: title + description rewritten around the NEW scope, one comment closing out the old scope
and stating the score change, then `refined`. Not `needs input`: the owner's direction was explicit;
only implementation defaults are unconfirmed, and they are written into the Technical notes.

## Verified facts (origin/develop, 2026-10-14)
- TaskManager: rows live in `DefinitionOfReadyItems` / `DefinitionOfDoneItems`; the gate reads them
  synchronously in the move transaction (`VerifyGateService.CheckChecklist`). `Entities.cs` and
  `docs/checklist-gates.md` call keeping them in the DB a "documented deviation" from the design doc
  and say a later knowledge-sync is out of scope - both must be updated by the work.
- `BoardsController.CreateKnowledgeProject` (task 4325) already creates + links a JengoKnowledge project:
  admin-only, entitlement-gated (`KnowledgeLinkActiveAsync`), uses `KnowledgeApi:BaseUrl/AdminKey`,
  named HttpClient "jengo-knowledge", sets `Board.KnowledgeProjectSlug`. There is no automatic call on
  board creation today.
- JengoKnowledge: `POST /api/projects/{slug}/files` (multipart, `allowNewVersion`) writes a new version;
  `GET /files` returns `CurrentVersionId` + `UpdatedAt` per file (cheap change signal, no webhook exists);
  `GET /files/{id}/content` returns the text; history/rollback exist (VersionsController, 4009).
- `ProjectAccessService.GetScopeAsync`: a global-admin caller gets Owner on every project, so the admin
  key can write files without a membership row - if the configured key is a global-admin key (not
  checked against prod; the implementer must test on a scratch instance).

## Refinement mechanics worth remembering
- A PUT of description + value + effort + urgency + risk + intent_confidence together on a backlog task
  did NOT auto-advance (status stayed backlog); the explicit `{"status":"refined"}` PUT worked, no gate.
- Description cap: 2485 chars AFTER CRLF inflation (count `\n`); a first draft of a 3-PR spec was 2864.
  Cut prose, not the Done-when list.
- `implementation_confidence` 85 and `review_confidence` 45 on the task belong to the shipped first
  scope; left untouched (not this stage's fields). The implementer of the new scope should overwrite
  them with their own judgment, same flag as in the 5433 note.
- `curl -o /c/temp/x.json` into a directory that does not exist writes nothing and (without `-f`) prints
  nothing, so the next Python read dies with FileNotFoundError / JSONDecodeError and looks like an API
  problem. `mkdir -p` the scratch dir first, or pipe `curl ... | python -c`.

## Open for the owner
Reply 'go' to confirm the five defaults from the 2026-10-13 comment (polling not webhook, one fenced rules
block per markdown document, project only when entitled, banner text, three PRs) or replace them.
