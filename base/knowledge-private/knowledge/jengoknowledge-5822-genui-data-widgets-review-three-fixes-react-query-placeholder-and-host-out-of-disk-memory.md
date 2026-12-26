---
title: JengoKnowledge 5822 (GENUI-03 data-bound widgets) review - three gaps a green build hid, and verifying a UI PR on a host with 0 MB free disk
source: task 5822 (JengoWork board 75), PR <github-org>/jengo-knowledge #70 merged as 4a70a4b, 2026-10-19
type: discovery
date_integrated: 2026-10-19
tags: [jengoknowledge, genui, react-query, review, playwright, host-resources, stacked-pr, completion-evidence-gate]
relevance_to_jengo: the same early-return-on-isPending trap exists in any widget that refetches on a filter change; and the host can be too full to build, which looks like a code failure
---

# What the review found (PR #70, live GenUI widgets)

Build, 571/571 tests, oxlint and the node mapper tests were all green before the review. The PR had **no
browser run at all**, and three things only showed there or in a spec re-read:

1. **Spec item silently dropped.** Task item 3 asks for a detail panel "met relaties en bronvermelding
   (file/web page marker, like the Entities tab)". The plan comment promised "+ bron"; the PR comment and code
   had relations only. The data was already there: `GET /entities/{id}/source` returns
   `{type:file,fileName}` or `{type:page,pageTitle,pageUrl}`. Fixed with a pure `sourceToDetail()` mapper (a
   "Bron" row for a file, an `open_url` chip for a page with an http(s) URL only) and one extra query per
   *opened* entity (not per card, so no N+1).
2. **List endpoint returns superseded versions.** `GET /websites` returns every crawl version (current
   first, `isCurrent=false` for old ones; the Sources tab greys them). A "sources overview" widget must filter
   `isCurrent !== false`; the RAG index only uses current ones too.
3. **`if (query.isPending) return <Loading/>` after a query-key change replaces the whole widget.** The
   explorer put the class dropdown and the card grid *inside* the same component as the early return, so every
   class change and every "Toon meer" (limit is part of the key) unmounted the dropdown and the card grid, and
   with it the grid's own `selected` state, closing the open detail panel. Fix: `placeholderData:
   keepPreviousData` (TanStack v5) so only the first load shows the placeholder, dim the grid while
   `isPlaceholderData`, and `key={classUri}` on the grid so a *filter* change resets the card-index selection
   (a selection is an index, so keeping it across a different list would open a different entity), while
   "Toon meer" keeps it (same ordering, longer list). A MutationObserver counting "Entiteiten laden" in the
   DOM turned the flicker into a number (1 before, 0 after).

Test-design trap while verifying: the standalone entity-graph widget in the same message and the explorer's
detail share the react-query key `['genui-graph', slug, id, depth]`, so clicking a card made **no new request**
(cache hit within staleTime). My first assertion "a /graph request fires on click" failed for a correct
reason; assert on the total request count for that id instead (1, depth=1).

# Verifying a UI PR when the host is out of resources (2026-10-19)

Symptoms and what they actually were:

- `dotnet test` -> `IOException: There is not enough space on the disk` (`obj/.../ref/*.dll`). C: had **3 MB
  free** (`df -m /c`, `(Get-PSDrive C).Free`), 47 GB sitting in `C:\temp\*` task scratch dirs. This is the
  same host condition as the disk audit (task 5187): do not delete other sessions' `C:\temp\t<id>` dirs
  (cleanup needs the owner's approval there); I removed only three 2-6 day old
  `%TEMP%\jengo-agi-self-deploy-2026101*` staging dirs (365 MB, finished deploys) and my own artifacts.
- Then `node` OOM on `vite` dev, `bash: fork: Resource temporarily unavailable`, tool spawn `EUNKNOWN uv_spawn`:
  **commit limit exhausted** (`FreeVirtualMemory` ~300 MB of 36 GB; two `llama-server` processes hold ~19 GB and
  the pagefile cannot grow on a full disk). `vite build` (rolldown) failed with `memory allocation of N bytes
  failed`. What worked: stop my own scratch API first (taskkill by its saved PID only), then
  `RAYON_NUM_THREADS=2 TOKIO_WORKER_THREADS=2 UV_THREADPOOL_SIZE=2 NODE_OPTIONS=--max-old-space-size=300 npx
  vite build`; serve `dist` from the API's `wwwroot` instead of running a Vite dev server (one process less),
  created before the API starts (WebRootPath is read at startup).
- Scratch-instance recipe that needed no model: start the built API DLL with `ConnectionStrings__Default`,
  `FileStorage__Root`, `Urls`, seed through the REST API (admin key printed at first start), and insert the
  assistant messages that carry the `genui` blocks **straight into `ChatMessages`** (conversation `UserId` must
  be the UI user or the conversation list is empty). Stub the model only if the chat itself is under test.
- `git worktree remove` on a worktree whose `node_modules` is a junction to another worktree: run
  `cmd /c rmdir frontend\node_modules` first so nothing can be followed through the link.

# Process facts

- **Stacked chain:** #71 (5824) is based on this PR's branch, #72 on #71, #73 on #72. Merged #70 with
  `--squash` and WITHOUT `--delete-branch` (deleting it auto-closes #71 for good); retargeting #71 to develop
  is the 5824 reviewer's step. Reviewer fixes were pushed to the PR branch before the merge (repo precedent:
  #68, #69, #64).
- **`completion_evidence` gate, `evidence_unverifiable` ("GitHub could not be reached")** needed THREE PUT
  attempts at 10 s spacing (the 4822 note saw one retry suffice). Post the comment once, then retry the status
  PUT; do not move to needs input for this. The score fields travel in the same PUT and echoed back
  (`review_confidence 80`, `test_confidence 74`).
- Live check of the new `GET /api/projects/{slug}/search`: 401 unauthenticated, 403 non-member (same as
  `/entities`), 400 empty or missing `q`, 404 unknown project, `topK=1000` capped, keyword fallback when no
  embedding service. Cost note: one embedding call plus a full chunk scan per request.

See also: taskmanager-4822-timed-out-run-unpushed-merge-shared-origin-develop-moves-completion-evidence-github-retry.md
