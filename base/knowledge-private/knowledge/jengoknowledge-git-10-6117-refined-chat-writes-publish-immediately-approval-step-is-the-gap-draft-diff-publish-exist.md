# JengoKnowledge GIT-10 (task 6117): chat edits publish immediately - the approval step is the gap, draft/diff/publish already exist

Refined 2026-10-20 (JengoWork board 75 JengoKnowledge, task 6117, AI-assisted repository navigation and editing). Final state
`refined`, V13 / E13 / U3 / R40 / IC66. Series baseline: [[jengoknowledge-git-series-6104-baseline-db-first-mirror-credential-resolver-subprocess-git]];
fork it must not wait for: [[jengoknowledge-git-02-6105-write-back-repo-vs-db-first-fork-handed-down-by-git-01-needs-input]].

## Core claim

The ticket reads as "give the agent four tools (read_file, write_file, list_files, search_chunks)". On develop (<github-org>/jengo-knowledge)
those exist already, among **52 agent tools** (the ticket's "22" is stale): `search_knowledge`, `list_files`, `read_file`, `write_document`,
`update_document` plus the whole Git-parity set (`write_draft_document`, `diff_document_versions`, `publish_document_branch`,
`discard_document_branch`, `list_document_versions`, `rollback_document`). The real gap is the approval step.

## Facts a later session would otherwise re-discover (all from origin/develop)

- `ChatService.StreamAsync` is a server-side OpenAI loop (gpt-4o, `MaxToolIterations = 8`). Only the FINAL answer streams, in 400-char
  slices; `ConversationsController` frames each slice as `data: <json string>` and stores the concatenated text as the assistant message.
  There is no structured side channel, so a proposal card has to travel inside the message text (a server-written fenced block, the way
  genui blocks are rendered) or it is lost on reload.
- Write tools run IMMEDIATELY in chat: `tools.ExecuteAsync` with `ActorChannel = Chat`. The only gate is `MutatingTools` x
  `MemberScope.Write`. The system prompt says "use the write tools and report exactly what you did", and confirmation is only asked for
  delete and regenerate. So "show a diff, user approves" is a behaviour change, not an addition.
- Drafts (`DocumentBranches`, `DocumentBranchVersions`) are the right vehicle: a draft never reaches search, chat, exports or the git mirror
  until published; saving a draft is exempt from the commit-message policy, publishing is not; text documents only (`422 draft_unsupported`
  for PDF/Office); publish merges three-way when the file moved on and answers `merge_conflict` otherwise. The History tab already renders
  "Changes vs published" and `Publish...` (`DocumentHistory.tsx`).
- `list_files` is flat: id, name, type, updated, version; no folder path, name filter only, 100 rows. Once GIT-11 makes each repo a top-level
  folder, the same path in two repos is ambiguous. `write_document` finds an existing file only at the root (`FolderId == null`).
- `read_file` cuts at 15000 chars with a "...(truncated)" marker. A model that rewrites a file from truncated text and saves it destroys the
  tail. Hence the spec: the agent proposes a TARGETED change that the server applies to the full current text; the diff is computed by the
  server, never written by the model (also the defence against a document that tells the agent to rewrite another one).
- The example names in the ticket (agent_identiteit, bedrijfsprofiel, doelen.md) exist nowhere in the code; they come from the jengo-a third party use
  case (GIT-12). Treat them as examples, not features.

## Decisions taken in the spec (so the next session does not reopen them)

1. "Commit" = a new published version. On a repo-linked project, approve goes through the editor's save path, so GIT-02's push needs no chat
   code. GIT-02's open A (database first) / B (repo first) question does NOT block this ticket; re-check only when GIT-02 lands.
2. All chat writes of document text become proposals, new files included. MCP/REST callers are unchanged. Existing e2e scripts that drive
   `write_document` through the chat mock-LLM seam (`OpenAI:BaseUrl`) must be adapted.
3. First slice is buildable on today's develop; GIT-01, GIT-11 and GIT-02 only add the repo-linked behaviour.

## Process traps seen this session

- `skills/clickup-refinement.md` is 727 KB with very long lines: `Read` refuses it, and 130-line chunks still exceed the token cap. Use
  `offset`/`limit` of ~60 lines, or grep the headings first.
- In the Bash tool `python C:\projects\...\vault-api.py` loses its backslashes (`C:\\projects\\projectsjengo...`); PowerShell runs the same
  command correctly. Description cap 2485 chars: the first honest draft was 2896, so budget links (each title link costs ~150) up front.
