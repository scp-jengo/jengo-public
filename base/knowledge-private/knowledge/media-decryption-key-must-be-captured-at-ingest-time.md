---
title: Encrypted media references need the decryption key captured at ingest — never retrofittable
source: task 869ecw8du (whatsappbridge, "Messages page: render media messages properly")
type: pattern
date_integrated: 2026-08-03
tags: [whatsapp, dawa, encryption, sqlite, schema-migration, headless-verification, orchestration]
relevance_to_jengo: recurring implementation pattern for any bridge/store that persists a
  reference to encrypted external content (CDN URL, blob storage key, S3 object) without
  its decryption material
---

# Encrypted media references need the decryption key captured at ingest

## Core Claims

1. A WhatsApp media message's CDN URL (`mmg.whatsapp.net/...`) is useless on its own — the
   file is AES-CBC encrypted and the browser (or any client) needs the per-message
   `MediaKey` (HKDF-derived from a random 32-byte key) to decrypt it. Storing the URL
   without the key produces a permanently dead link, not a temporarily-broken one.
2. This bridge's durable message store (`Messages` table, task 869ecbkv7) captured
   `MediaUrl` from day one but never `MediaKey`/`MimeType` — the in-memory `WhatsAppMessage`
   record already had `MediaKey` available (`Dawa.Messages.IncomingMessage.MediaKey`), it
   just wasn't threaded through to the SQL INSERT (`PersistMessageToDatabase` in
   `WhatsAppBridgeService.cs`).
3. Because the key is derived once per message and never stored anywhere else (not on the
   CDN, not re-derivable from the URL), a message ingested before the fix can NEVER be
   downloaded later — there is no backfill possible. The only correct response for those
   rows is an honest "media niet beschikbaar" in the UI, not a broken link and not a retry loop.
4. The actual download/decrypt capability already existed in `Dawa.WhatsAppClient.DownloadMediaAsync`
   (shipped in the already-merged `feat/media-message-cdn-upload` PR #16) — the gap was
   purely "the key never reached the row that would need it," not missing crypto.

## Key Concepts

- **MediaKey**: 32-byte random key generated at encrypt time (sender side) or received in
  the message proto (receiver side), HKDF-expanded into IV/cipher-key/MAC-key/ref. Required
  input to decrypt, alongside the ciphertext at MediaUrl.
- **Self-healing schema**: this codebase doesn't use EF Core migrations for the `Messages`
  table (old `Migrations/` folder is stale — the app calls `EnsureCreated()`, which only
  creates tables on a brand-new DB). New columns on an existing table are added via a raw
  `ALTER TABLE ... ADD COLUMN` at startup, guarded because **SQLite has no
  `ADD COLUMN IF NOT EXISTS`** — you must catch the "duplicate column name" exception instead:
  ```csharp
  try { db.Database.ExecuteSqlRaw("ALTER TABLE Messages ADD COLUMN MediaKey TEXT NULL"); }
  catch (Exception ex) when (ex.Message.Contains("duplicate column name", StringComparison.OrdinalIgnoreCase)) { }
  ```
  This mirrors the existing `CREATE TABLE IF NOT EXISTS` / `CREATE INDEX IF NOT EXISTS`
  self-heal already in `Program.cs` — extend that same block, don't create a separate one.

## Architecture / Mechanism

Ingest path: `Dawa.WhatsAppClient` decrypts the incoming proto → `IncomingMessage` (has
`MediaKey`, `MimeType`, `MediaUrl`) → `WhatsAppBridgeService.StoreMessage` → in-memory
`WhatsAppMessage` (already captured `MediaKey`) → `PersistMessageToDatabase` (previously
dropped `MediaKey`/`MimeType` on the floor). Fix: thread both through to the INSERT.

Read/serve path (new): `GET /store/messages/media?chatJid=&messageId=` looks up the row's
`MediaUrl`+`MediaKey`+`MimeType`, calls the existing `DownloadMediaAsync`, streams bytes
back. The raw key is never sent to the frontend — only a `mediaAvailable: bool` flag on
`store/messages`, so the client can render either a working download chip or a disabled
"media niet beschikbaar" label without ever handling key material.

## Implications for Jengo

Generalizes beyond WhatsApp: any time a task involves persisting a reference to encrypted
or otherwise-only-once-available external content (signed CDN URLs with expiring tokens,
client-side-encrypted blob storage, one-time download links), check whether the
decryption/access material is captured **at the moment of the event**, not assumed
recoverable later. If a bug report says "the link doesn't work" for old records, the fix
for new records may be trivial while old records are permanently unfixable — say so
explicitly instead of implying a full backfill is coming.

## Connections to Existing Knowledge

- Headless-session UI verification without a browser tool is a recurring gap — see
  [[headless-orchestration-no-browser-mcp-transient-playwright-install]] (transient
  Playwright install) and [[signalr-hub-auth-verify-via-negotiate-endpoint-no-browser-needed]]
  (auth-gate verified via curl, no browser needed at all). This task adds a **third**
  pattern to that family, documented separately: see
  [[headless-verify-json-contract-via-seeded-throwaway-db-instead-of-browser]].

## Actionable Takeaways

- When adding a new persisted field to an existing SQLite-backed table in a codebase that
  uses `EnsureCreated()` + raw self-heal SQL (not EF migrations), add the column to BOTH
  the `CREATE TABLE IF NOT EXISTS` (so fresh DBs get it immediately) AND a guarded
  `ALTER TABLE ADD COLUMN` (so existing DBs self-heal) — verify both paths, not just one,
  by testing against a database primed with the OLD schema.
- Never expose a raw decryption key to the frontend when a server-side proxy endpoint can
  do the decrypt-and-stream instead — keeps the key server-side only.
