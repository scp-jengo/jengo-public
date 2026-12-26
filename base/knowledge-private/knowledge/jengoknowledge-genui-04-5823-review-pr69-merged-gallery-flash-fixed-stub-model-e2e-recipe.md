---
title: JengoKnowledge GENUI-04 (task 5823) review - PR #69 merged, empty-state gallery flashed over existing chats, stub-model e2e recipe for chat features
source: JengoWork task 5823 (board 75), review session 2026-10-18; PR <github-org>/jengo-knowledge#69, squash 4c99e1a on develop
type: project
date_integrated: 2026-10-18
tags: [jengoknowledge, board-75, task-5823, genui, review-lane, empty-state, loading-state, stub-model, playwright, stacked-pr]
relevance_to_jengo: 5822 (GENUI-03 data-bound widgets) builds on the same contract/prompt; any future chat-UI review on JengoKnowledge can reuse the stub-model recipe
---

# What PR #69 built
- `ChatService.BuildGenUiInstruction`: a compact (<3k chars) genui contract appended to the system prompt only when the user message contains a trigger word (NL + EN, substring match). Plain factual questions get no contract. The 16k-char budget (`RagService.ContextBudgetChars`) is for the RAG chunks and is separate, so the contract does not eat it.
- `GenUiValidator`: shallow check of every ```genui block (valid JSON, one object root, known type). One repair iteration inside the existing max-8 tool loop, BEFORE the answer is sliced into SSE chunks (the final answer is complete by then), then ship as-is if still broken. `max_tokens` 2048 -> 4096.
- Empty chat shows a 4-card gallery rendered through the normal `GenUiBlock` (cards carry `send_prompt` CTAs, prompts contain the trigger words).

# The defect the review found and fixed (in the PR, before merge)
The gallery was gated on `messages.length === 0 && !streaming`. `messages` is local state that is `[]` until the query for the selected conversation's history has returned, so opening an EXISTING chat showed the gallery (with live "Probeer het" buttons that would post into that chat) for the length of the request. Build, 560 tests and the PR's own "empty chat shows gallery" check all passed; only a browser run with a delayed `GET .../messages` showed it. Fix: also require the fetched history (`msgs?.length === 0`) to be confirmed empty. General rule: an empty state must be keyed on server-confirmed emptiness, never on a local list that is also the initial value while loading.

# Reusable recipe: end-to-end check of a chat feature with a stub model
- `OpenAI:BaseUrl` is a test seam in `ChatService` (`{base}/v1/chat/completions`); point it at a tiny `ThreadingHTTPServer` that records every request and answers by the last user message. A stub that detects the repair note (a `system` message containing "broken ```genui") can return a broken block first and a good one second, which proves the repair pass AND that exactly one repair happens (count calls per user message).
- Scratch instance: `Start-Process dotnet <API dll> --urls http://<ip-address>:<port> -PassThru` with `ConnectionStrings__Default`, `FileStorage__Root`, `GitMirror__Root`, `OpenAI__ApiKey`, `OpenAI__BaseUrl`; admin key is in stdout (`=== ADMIN KEY`); vite dev server with `VITE_PROXY_TARGET`; kill by captured PID (`taskkill /F /T /PID <cmd pid>` for the vite wrapper only).
- Create a plain editor user + project through `/api/admin/users`, `create_project` over `/mcp`, `/api/projects/<slug>/members`; log in and inject `jk_session` into localStorage. Delay the history GET with `page.route` to expose any loading-state flash.
- Keyword gate is substring based: "show me how the API works" and "cartoon" also attach the contract (harmless prompt cost, no forced widget). Word-boundary matching would lose Dutch inflections (toont, overzichten).

# Process notes
- #68 (GENUI-02, the stack parent) squash-merged to develop minutes before this review started, but the first `gh pr view` still showed it OPEN/CONFLICTING and its branch was not deleted, so #69 stayed open with the stale base. Check `git log origin/develop` and the sibling's AGENT_PROGRESS entry before treating a stacked parent as unmerged. Then: retarget with `gh api -X PATCH repos/<o>/<r>/pulls/<n> -f base=develop`, merge develop in (the only conflict was both sides appending to AGENT_PROGRESS.md), re-verify the merged tree, `git diff origin/develop <head>` must be the task's own files only.
- Sidebar conversation preview (`lastMessage`) shows raw "```genui {..." for widget answers (pre-existing from GENUI-01, not fixed here).

# Open
- Never exercised against the real model: whether gpt-4o spontaneously emits a valid widget for "geef me een interactief overzicht van dit project" is a human check after deploy.
- Data-bound explorers (token-budget answer) are GENUI-03 (task 5822), not built.
