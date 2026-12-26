---
title: Marketing Machine (Lou) 4852 - Brand Strategy block layer design: 14 blocks, global definition tables, folder rule, and the gaps found in JK code
source: JengoWork task 4852 (board 86), PR #42 on <github-org>/jengo-knowledge, 2026-10-04
type: project
date_integrated: 2026-10-04
tags: [marketing-machine-lou, board-86, jengo-knowledge, design-doc, block-layer, task-4852, task-4916]
relevance_to_jengo: root of the board-86 chain; later sessions on 4853-4859 and 4916 build against this document and against the code facts recorded here
---

# Brand Strategy block layer (task 4852)

Deliverable: `docs/brand-strategy-blocks.md` in <github-org>/jengo-knowledge (PR #42, status review) and the same text in JK project
`marketing-machine-lou` (id 95, file 528). Task moved to `review`, implementation_confidence 62.

## Core Claims

1. **The block structure survived in the JK project description, not in the ticket.** The refinement pass had rewritten 4852 and lost the
   original "14 labels", but `GET /api/projects/marketing-machine-lou` still carries the owner's text: Strategic Direction (Brand Substance:
   Purpose/Vision/Mission/Values, Positioning: Audience/Competitors/Difference) + Strategic Expression (Character: Personality/Brand Voice,
   Verbal: Messaging F/W, Story F/W, Name/Tagline/Promise, Visual: Visual Identity/Presence). When a refinement erases source facts, look at
   the target system's own description fields before asking for the artefact (the screenshot was never on any server).
2. **13 vs 14 is a counting error: 4+3+2+3+2 = 14.** "Name/Tagline/Promise" is one label, so one block. Chosen: 14, with definitions as data
   so a correction (retire/merge one) needs no code. Still unconfirmed by Lou (open point 1 in the doc): the labels, "F/W = Framework" and group
   order come from the description, not the picture.
3. **No task owned the block definition store.** 4854-4859 all assumed "block definitions" existed; none built them. Filed 4916 (backlog) and
   made it a hard predecessor on 4854, 4853, 4855, 4856, 4858, 4859. Pattern: for a design task at the root of a chain, grep each sibling for
   what it ASSUMES exists, then check that some sibling builds it.
4. **Design decisions (mine, flagged in the doc):** definitions live in global tables `BrandBlockGroups`/`BrandBlocks`/`BrandBlockRevisions`
   (no ProjectId, seeded, never overwritten); explanation text and video URL each have a draft/approved state, editing resets approval, approval
   needs every user in `BrandBlocks:Approvers`; editors = JK admins + Write on the workspace project; brand projects hold `/blocks/<slug>` folders
   and a status derived from documents (`<slug>--confirmed.md`, `<slug>--examples.md`); generated items get include-in-chat off.
5. **JK code facts (develop @ 8357988) that the siblings had wrong or missing:**
   - `write_document` (chat tool + MCP bridge) writes only to the project root (`FolderId == null`), also in its `expectedVersion` lookup; REST
     upload takes `folderId`. 4853/4856 said "reuse write_document" without that caveat.
   - `POST /folders` does not look for an existing folder and there is no unique index, so idempotent creation must be lookup-or-create.
   - Git mirror writes `files/<Sanitize(name)>` for every folder (same name in two folders collides; push ingest `byPath.TryAdd`), and push
     ingest rejects subdirectories. 4854's "one folder level (files/blocks/<slug>/...)" is actually two levels.
   - `RagService` filters on `FileRecord.IncludeInChat` only (not file type); `EntityExtractionService` ignores it. So generated text re-enters RAG
     unless written with include-in-chat off, and still feeds the graph unless extraction skips it.
   - Projects are created in `AdminController.CreateProject` and MCP `create_project`; there is no template hook.
   - Existing look-alikes that must not be reused: `ApprovalState` enum (visual assets), `WikiPage` Draft/Published (per project), `DesignDnas`
     (the append-only pattern worth copying for revisions).
6. **Workspace vs brand project.** 4858 says to import Lou's brand into `marketing-machine-lou`, the same project that holds the design docs. Design
   docs would then be chunked, embedded and entity-extracted as brand knowledge. Doc 4.6 recommends a separate brand project; the owner decides.

## Mechanics worth keeping

- JK admin key: vault entry, usable as `Authorization: Bearer km_...` (read the secret inside a script, never print it).
  Upload a document with multipart `POST /api/projects/{slug}/files` (fields fileType, commitMessage, allowNewVersion), then
  `PATCH /api/projects/{slug}/files/{id}` `{"includeInChat":false}`; verify with `GET .../content` and a sha256 compare.
- Git Bash rewrites a leading-slash argument (`/api/projects`) into `C:/Program Files/Git/api/projects` before native Python sees it; pass paths
  without the leading slash or set `MSYS_NO_PATHCONV=1`.
- Sibling task descriptions sit at 2400-2470 characters against the 2485 cap: build each edit as (old, new) pairs in a script, assert the old text
  occurs once, assert ASCII, assert length, then PUT and re-GET (all six fit).
- A Bash heredoc holding Python with an odd number of single quotes aborts the whole call; write the script with the Write tool instead.
- The `todo -> review` lane gate bit again (HTTP 403 on board 86, third-plus recurrence): PUT `busy` first, post a comment AFTER entering `busy`,
  then PUT `review` + `implementation_confidence`. The TODO dispatch prompt (AgentCoordinator.cs, mission step 9 and the JENGOWORK STATUS GATE note)
  still does not say so; fixing that prompt is the durable fix. See [[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]].

## Connections

- [[marketing-machine-lou-board86-dependency-chain-and-demo-walkthrough-refinement-4858]] (chain 4852-4859; the 13-vs-14 and git-read-only flags are now resolved/answered)
- [[marketing-machine-lou-4859-explanation-content-template-level-video-upload-ingests-into-brand-rag]] (video URL at definition level, approval state)
- [[jengoknowledge-jk-platform-state-plus-board-n-list-id-convention-4398]] (JK platform state)
