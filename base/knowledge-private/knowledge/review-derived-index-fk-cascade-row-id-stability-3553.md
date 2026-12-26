---
title: Review check - a new join table hung off a derived/re-indexed table only survives if that table's upsert keeps row ids (jengo-live-meeting Folders, task 3553)
source: JengoWork task 3553 / PR <github-org>/jengo-live-meeting#52 review, 2026-09-24
type: pattern
date_integrated: 2026-09-24
tags: [review, sqlite, foreign-key, on-delete-cascade, derived-index, upsert, jengo-live-meeting, data-loss]
relevance_to_jengo: any review of a feature that stores USER-CURATED data (folders, tags, pins, notes) in a table that points at a row the app rebuilds from files; a green unit suite proves nothing about this because tests seed rows once and never re-index
---

# The check

jengo-live-meeting's `meeting` table is a **derived index over transcript `.md` files**
(`backfill.ensureFresh` re-reads any file whose mtime changed, before every list read, and a live
meeting rewrites its file on every autosave). The Folders PR (`meeting_folder`) hangs a
user-curated join table off `meeting(id)` with `ON DELETE CASCADE`.

That is only safe if re-indexing keeps the meeting's row id. If the index refresh were
`INSERT OR REPLACE` / delete-then-insert, every autosave would silently empty every folder
containing that meeting: no error, no failing test, and the unit test that asserts "a meeting
removed from the index takes its folder memberships with it" would even pass.

**Verdict here: safe.** `upsertMeeting` (lib/db/index.js) is `INSERT ... ON CONFLICT(transcript_path)
DO UPDATE ... RETURNING id`, so the id is stable; the only `DELETE FROM meeting` is for a transcript
file that no longer exists (intended cascade). Confirmed empirically, not just by reading: scratch DB,
`backfillAll`, create folder + add member, rewrite the md (new title, later mtime), `ensureFresh` ->
same row id, membership intact, folder shows the new title.

## How to apply

When a diff adds a table with an FK (especially CASCADE) to a table that a background/lazy
re-index writes:
1. Grep the parent table's writers for `REPLACE`, `DELETE FROM <parent>`, and drop/recreate in
   migrations. Only `ON CONFLICT DO UPDATE` (or a plain UPDATE) preserves ids.
2. Run the 10-line scratch-DB repro above; do not accept the PR's own tests as evidence, because they
   seed rows once and never exercise the refresh path.
3. Same session, same family: simulate the upgrade of a pre-feature database (build the old schema
   from `git show origin/develop:lib/db/schema.sql`, set `schema_version` to the old value, open it
   with the new code, exercise the feature, reopen to prove idempotence). `CREATE TABLE IF NOT EXISTS`
   plus a `schema_version` bump is the convention there; no ALTER needed for pure additions.

## Related

- [[jengo-live-meeting-windows-host-test-harness-quirks-and-fake-upstream-preload-3554]] (how to run the
  suite on this host; the Playwright and iam-only quirks apply unchanged)
- Same failure shape as the "shared snapshot reused for a new purpose" review checks: the assumption
  ("rows are stable") lives in code the diff never touches.
