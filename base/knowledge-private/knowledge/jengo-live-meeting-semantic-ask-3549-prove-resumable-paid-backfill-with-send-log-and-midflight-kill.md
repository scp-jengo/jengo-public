---
title: Proving a paid-API backfill is resumable and never double-charges - log every send, then kill it mid-request
source: JengoWork task 3549 (jengo-live-meeting PR #50, semantic paraphrase search for Ask Jengo)
type: pattern
date_integrated: 2026-09-24
tags: [verification, embeddings, backfill, resumable, sqlite, jengo-live-meeting, openai]
relevance_to_jengo: "Resumable / no lost or re-charged rows" is a Done-when on many backfill tasks. Unit tests with a fake embedder prove the logic; they do not prove what the real account was charged. This is the cheap way to prove it.
---

# Proving a paid-API backfill is resumable and never double-charges

## The claim to prove
"Safe to stop and restart, no lost or re-charged rows." A fake embedder in a unit test shows the
SELECT/UPDATE logic is right. It cannot show how many texts the real endpoint received.

## Technique (about 40 lines, all in a scratch dir, real key, COPY of the real DB)
1. **Preload wrapper** (`node --require preload.js script.js`): monkeypatch
   `OpenAI.Embeddings.prototype.create` to append every input text to a log file, then call the original.
   Log BEFORE the request goes out - that is the moment the account is charged, so a kill during the
   request still shows up in the log.
2. Copy the live DB with better-sqlite3 `backup()` from a readonly handle (safe against a live WAL DB; the
   live install is never written).
3. Run the real CLI three ways and diff the log against the DB afterwards:
   - graceful stop (`--max-batches`, same code path as Ctrl-C: stop between batches), then resume
   - hard `child.kill()` (TerminateProcess) right after a batch was stored
   - hard kill **while a request is in flight**: poll the send log every few ms and kill when the next
     batch has been requested but cannot have been stored yet
4. Assert: every embeddable row has a vector; `total sent - distinct sent` (re-sends) is 0 for graceful and
   at most one batch for the mid-flight kill; a finished DB sends nothing on the next run.

Result on 3549: graceful stop 0 re-sends; mid-request kill re-sent exactly 64 texts (one batch); no row lost.
State the bound honestly ("at most one in-flight batch") instead of claiming zero - a hard kill between
response and commit always wastes the batch.

## Design that made it provable
- Pending work is derived from the data (`embedding IS NULL OR embedding_model IS NOT @model`), never from
  a cursor, and each batch commits in its own transaction right after its response.
- Write-back keyed by text, not row id: the vector is a function of the text.

## SQLite rowid reuse hides re-index bugs
`replaceSegments()` deletes and re-inserts a meeting's rows. On a table WITHOUT `AUTOINCREMENT`, if the
meeting's rows are at the tail of the table, the re-insert reuses the very same ids (observed:
`[191499,191500]` -> `[191499,191500,191501]`). So:
- "ids changed" is NOT a reliable proof that a re-index happened - prove it from the embed log instead
  (`[embed] 1 segment(s) embedded` after a re-save that added one line);
- an id cursor would look fine in a tail-only test and break for any meeting in the middle. Test carry-across
  with a meeting that is NOT last, or assert on text, not ids.

## Also confirmed
- Boot re-index of all 47 meetings re-embedded nothing (vectors carried by text) - the strongest real-data
  proof that a routine re-index does not wipe embeddings.
- A hand-written paraphrase set (10 questions sharing no content words with their answer line) gave
  keyword-only 0/10 vs hybrid 7/10; report the miss rate, do not claim 10/10.
- Pre-existing bug spotted while verifying, filed separately as JengoWork 4050 (matchItems LIKE substring:
  "bread" matches "breadcrumbs" and defeats the empty state).

## Related
- jengo-live-meeting-mcp-control-3929-opt-in-key-scope-fake-openai-base-url-and-8dot3-tmpdir-libuv-crash.md
- (agent memory) bash-tool-quoted-heredoc-halves-backslashes-use-write-tool (hit again: `split('\n')` inside a quoted python heredoc)
