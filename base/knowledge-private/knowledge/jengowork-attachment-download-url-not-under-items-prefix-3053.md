---
name: jengowork-attachment-download-url-not-under-items-prefix-3053
description: JengoWork's real attachment-download route is /api/attachments/{id}, not /api/items/{itemId}/attachments/{id} — the wrong URL returns HTTP 200 text/html (the SPA shell), not an error
metadata:
  type: project
---

Task 3053 (a client Insights, JengoWork board 2) had a design PDF + reference JPGs + an
emblem ZIP attached. Listing them via `GET /api/items/{itemId}/attachments` works and returns
`[{id, fileName, contentType, sizeBytes, uploadedUtc}]` — but that response has NO `url`/`href`
field, and the natural guesses for a download route are all wrong and fail silently:

- `GET /api/items/{itemId}/attachments/{id}` → HTTP 200, `text/html`, 1041 bytes (the JengoWork
  SPA's own `index.html`, an SPA-fallback 200, not the file)
- `GET /api/items/{itemId}/attachments/{id}/download` → same silent HTML fallback
- `GET /api/v2/attachment/{id}` (the ClickUp-v2-shaped guess) → same silent HTML fallback

The REAL route, confirmed working (`Content-Type` matched the real file, byte-for-byte correct
size): **`GET /api/attachments/{id}`** — flat, no `/items/{itemId}/` prefix at all, despite the
list endpoint living under `/items/{itemId}/attachments`.

**Why this is dangerous, not just inconvenient:** every wrong guess returns HTTP 200 with a
plausible-looking `Content-Type` header lie risk is low (it's `text/html`, easy to catch by
checking `content_type`/first bytes) — but a script that blindly `curl -o file.pdf` without
checking either would silently save a 1KB HTML shell under a `.pdf`/`.jpg`/`.zip` name and only
fail much later (e.g. `unzip`/`fitz.open()` erroring on a corrupt file, or worse, a downstream
step reading a stale/wrong "file" that opens fine as HTML). Always check `size_download` and/or
`content_type` from `curl -w` immediately after any attachment download on this host, before
trusting the file landed.

See also `jengo-knowledge-private/knowledge/jengowork-f24-evidence-gate-wrong-attachment-endpoint-459.md`
for the sibling upload-side gotcha (`/api/items/{itemId}/attachments`, not the ClickUp-v2-shaped
`/api/v2/task/{id}/attachment`) — this doc is the download-side counterpart, on the same
mismatched-URL-shape theme.
