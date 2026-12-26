---
title: JengoKnowledge 5824 (GENUI-05 persist + reuse) testing pass - PASS 82, but a CRLF genui fence renders in the viewer and still leaks raw JSON into RAG chunks, and nothing unit-tests the two indexing call sites
source: task 5824 (JengoWork board 75), run 1479, PR <github-org>/jengo-knowledge #71 (merge 670db8d, live as cb4be42 / v1.0.138), 2026-10-24
type: discovery
date_integrated: 2026-10-24
tags: [jengoknowledge, genui, rag, chunking, crlf, regex, testing, mutation-check, playwright, handler-outcome]
relevance_to_jengo: a server regex and a client regex that look equivalent can disagree on \r, so one side renders what the other side fails to strip; a pure-function unit test does not guard the call sites that use it
---

# Result

PASS, test_confidence 82, outcome `completed` -> `testing ready` auto-advanced to `deploy backlog`
(sh- id from the prompt, `POST /api/items/5824/handler-outcome`, comment 34584, attachment 2587).
Build 0 errors, dotnet 584/584, tsc clean, 27/27 real-browser checks on a clean scratch instance
(deployed bundle `index-C5GtgTns.js`, byte-identical to the public one, against an API built from cb4be42,
mock model through `OpenAI:BaseUrl`). Acceptance sentence verified end to end: panel -> save -> found under
Files -> opens interactive in the viewer with live data -> chat reload shows it again -> RAG chunks, `/search`
and the chat system prompt carry `[Interactief paneel: <title>]` and no genui JSON.

# The CRLF finding (not blocking, worth a small ticket)

- Backend `GenUiValidator.FenceRegex` is ```` ```genui[ \t]*\n(.*?)``` ````; the frontend segmenter is
  ```` ```genui(-html)?[^\S\n]*\n([\s\S]*?)``` ````. After the word `genui`, `\r` is not in `[ \t]` but is in
  `[^\S\n]`.
- Upload a `.md` with `\r\n` line endings and a genui block: the viewer renders it as a panel, the chunk text
  keeps the whole raw JSON, and `/search?q=card-grid` finds it. LF, `genui-html`, broken JSON, `.txt` and
  trailing-space fences were all replaced correctly.
- The chat's save button writes LF, so only documents authored on Windows or pushed through the git ingest are
  exposed. Fix: `[ \t]*\r?\n` in both fence regexes of `GenUiValidator` (the JSON fence and the html fence; the indexing replace reuses them).

# Guard gap (mutation check in a scratch worktree)

`RagService.CreateChunksForVersionAsync` (line 109) and `CreateChunksForWebsitePageAsync` (line 144) call
`GenUiValidator.ReplaceBlocksForIndexing`. Removing BOTH calls leaves all 584 unit tests green; the three unit
tests only call the pure function. Only an e2e that uploads a genui doc and reads `/files/{id}/chunks`
catches it, and none is committed for 5824. The same shape as the 4944 note (two guards that only e2e covers).

# Facts a later session can reuse

- Chunks appear only after the 60 s `EmbeddingBackfillService` loop (first run 15 s after start), and the first
  `GET /files/{id}/chunks` is empty until then; poll it instead of sleeping a fixed time.
- `EntityExtractionService` (120 s loop, first run 45 s after start) sends up to 10 000 chars of every
  `Generated` + `IncludeInChat` file's raw `TextContent` to the LLM, so a saved panel's JSON reaches the
  extractor (and the wiki/brand text readers). It posts to a hard-coded `https://api.openai.com`, so a scratch
  run with a dummy key needs `HTTPS_PROXY=http://<ip-address>:9` and `NO_PROXY=<ip-address>,localhost` or the test
  text leaves the box. The embeddings call is hard-coded the same way, so the semantic path cannot be mocked
  through `OpenAI:BaseUrl`; with egress blocked the query embedding is null and retrieval falls back to keyword
  search (same chunk `Content`, so the placeholder check holds).
- A mock model must be read from the WHOLE system prompt: when the question contains a GenUI trigger word the
  contract text comes first and the pre-retrieved `**Source:**` excerpts follow it. My first split at the
  contract hid them and made a correct run look like "no RAG context".
- Test-script traps (all mine): react-query `staleTime` is 30 s, so a viewer opened in the same SPA session
  shows the entities of the earlier chat render (hard-reload before asserting "fresh data"); the chat URL does
  not contain the conversation id (reopen via the Chat tab + the conversation title); the sidebar preview of
  an earlier run contains the panel title, so `get_by_text(title).first` matches before the reply finished
  (wait on the save button); an untitled panel is named `kb-interactief-paneel-<ts>.md`, `kb-paneel-` is only
  the empty-slug fallback; a quoted Bash heredoc halves `\\n` into a real newline inside a Python string (use
  the Edit tool for those lines).
- Live DB (read-only `mode=ro` select on `C:\stores\jengo-knowledge\db\knowledge.db`): 10 192 chunks, none with
  genui JSON; 0 live documents contain a genui fence, i.e. nobody has saved a panel on live yet.

See also: jengoknowledge-5822-genui-data-widgets-review-three-fixes-react-query-placeholder-and-host-out-of-disk-memory.md,
jengoknowledge-4944-provenance-policy-pr48-merged-testing-reviewer-recipe-live-db-snapshot.md
