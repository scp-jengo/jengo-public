---
title: JengoWork task-attachment list + download endpoint shape
source: task 3058 (a client Insights, a client Collection page photo)
type: discovery
date_integrated: 2026-09-09
tags: [jengowork, taskmanager, api, attachments]
relevance_to_jengo: any TODO/refinement task where a human replies with "see attached" (a photo, a document, a spreadsheet) needs this exact endpoint pair to actually retrieve the files
---

# JengoWork task-attachment list + download endpoint shape

## Core Claims

1. JengoWork task attachments are NOT listed or fetchable through the
   ClickUp-v2-compatible `/api/v2/task/{id}/...` surface at all — that
   surface has no attachment routes (`GET /api/v2/task/{id}/attachment`
   404s through to the SPA's `index.html`, HTTP 200 with `text/html`).
2. Listing a task's attachments uses a separate, non-v2 route:
   `GET /api/items/{taskId}/attachments` → JSON array of
   `{id, fileName, contentType, sizeBytes, uploadedUtc}`.
3. Downloading a specific attachment's bytes uses a THIRD, differently-shaped
   route: `GET /api/attachments/{attachmentId}` (flat, not nested under
   `/items/{taskId}/...`). This is the only one of ~7 plausible guesses that
   actually returns the binary (`Content-Type: image/jpeg`, `200`) — every
   other guess (`/api/items/{taskId}/attachments/{id}/download`,
   `/api/attachments/{id}/download`, `/api/v2/attachment/{id}`,
   `/api/items/attachments/{id}`, `/{id}/content`, `/{id}/file`) returns
   `200 text/html` (the SPA shell), not a 404 — so a naive check for HTTP
   success alone doesn't catch the wrong URL.

## Key Concepts

- **Three-endpoint split**: list (`/api/items/{taskId}/attachments`),
  download (`/api/attachments/{id}`), and the task's own metadata/comments
  (`/api/v2/task/{id}`, `/api/v2/task/{id}/comment`) are three unrelated
  route families on the same JengoWork host, not one consistent API surface.
- **SPA-fallback-masks-wrong-URL**: this app's server returns the React
  SPA's `index.html` (200, `text/html`) for any unmatched route rather than
  a 404 — the same trap already documented for the attachment-download
  endpoint used by jengo-agi's own evidence-gate uploader
  (`jengowork-f24-evidence-gate-wrong-attachment-endpoint-459.md`), now
  confirmed a second time from the read/download side, not just the
  evidence-gate's write side.

## Architecture / Mechanism

Given a task ID, to actually retrieve human-attached files:
```
GET /api/items/{taskId}/attachments        -> [{id, fileName, contentType, sizeBytes, uploadedUtc}, ...]
GET /api/attachments/{id}                  -> raw bytes, correct Content-Type
```
Both need the same `Authorization: {apiKey}` header as the v2 task API.

## Implications for Jengo

- When a ClickUp/JengoWork comment says "see attached" / "find the pictures
  attached" with no inline links, don't conclude the content is unreachable
  — check `/api/items/{taskId}/attachments` before treating the ask as
  `needs input` for lack of a source.
- Verify a downloaded attachment by content-sniffing (`file <path>` /
  checking magic bytes), not by HTTP status code alone — a wrong download
  URL guess here returns 200 with an HTML payload, indistinguishable from
  success by status code.

## Connections to Existing Knowledge

- `jengowork-f24-evidence-gate-wrong-attachment-endpoint-459.md` — the write
  (upload) side of this same attachment subsystem was already known to
  differ from the naive ClickUp-v2-shaped guess; this doc is the read side.

## Actionable Takeaways

- Add `/api/items/{taskId}/attachments` + `/api/attachments/{id}` to the
  standard JengoWork API reference alongside the v2 task/comment routes.
