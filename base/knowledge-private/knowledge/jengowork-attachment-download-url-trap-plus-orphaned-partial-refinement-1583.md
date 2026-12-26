---
title: JengoWork attachment download URL trap + orphaned partial-refinement pattern (task 1583)
date: 2026-09-14
tags: [jengowork, clickup-refinement, attachments, api-gotcha]
---

## Finding 1: JengoWork attachment download endpoint

`GET /api/items/{itemId}/attachments` (list) works and returns `[{id, fileName, contentType,
sizeBytes, uploadedUtc}]` with no download URL field. The actual file content is at
`GET /api/attachments/{id}` (singular, no itemId prefix) — NOT any of the plausible variants:
`/api/items/{itemId}/attachments/{id}`, `.../download`, `.../content`,
`/api/v2/task/{id}/attachment/{id}`. Every wrong variant returns HTTP 200 with
`content-type: text/html` and a ~1KB body that is JengoWork's own SPA `index.html` fallback —
silent, no error, easy to save as "the attachment" and only notice later (`file` reports
"HTML document" instead of the expected image type). Always verify a downloaded attachment's
`content-type`/`file` output before trusting it, exactly like the existing task-ID-mismatch
verification habit for GET/PUT responses.

## Finding 2: orphaned partial refinement (a new LIVE-STATUS-GUARD-adjacent pattern)

Task 1583 (backlog) had `value`, `effort`, and `intent_confidence` already non-null from a
refinement pass 4 days earlier, plus a later comment containing what looked like a drafted
replacement description — but the task's actual `description` field was untouched and status
was still `backlog`. This is a distinct failure mode from the documented LIVE-STATUS-GUARD
branches (AUTO-BLOCKED, low-end blind spot, mid-decision, intentional re-scope): here nothing
raced or auto-advanced — an earlier session set the scores, drafted a description rewrite,
posted it only as a **comment**, and never applied it via PUT nor moved status. The drafted
comment text was also less accurate than the original spec (vaguer, missing concrete
colors/dimensions) — a sign it was written without checking the task's own attachments.

Root cause of the missed context: the task description said "an image will be provided", and
an attachment already existed (uploaded by the human 3 days before that refinement pass) with a
plain-text comment "added the image, needs resizing" — but the earlier session's refinement
apparently never checked `GET /api/items/{id}/attachments` before concluding the task was a
from-scratch "creative asset generation" job and scoring it accordingly (low effort, generic
value).

**Generalizable rule:** for any backlog design/asset task whose description says a
file/image/document "will be provided" or "is not ready yet", always call the attachments list
endpoint before drafting a spec or scoring effort — a human may have already supplied it,
which can flip the task from "creative/uncertain" to "mechanical/well-defined" and changes
value/effort/intent_confidence materially. Don't trust a prior session's already-set scores at
face value if the description doesn't reflect the same understanding — re-verify against
current attachments/comments before reusing them.

## Resolution applied

Downloaded the real attachment via `/api/attachments/616`, confirmed it closely matched the
original design brief (transparent PNG, correct colors, correct layout), found the site's
header markup + a genuine light/dark mode toggle (`html[data-modus="licht"]`) in the actual
repo (`redesign-voorbeeld/site/*.html`, 8 pages sharing identical header markup), and rewrote
the description around the real remaining work (resize + light-mode recolor + wire into 8
files) rather than reusing either the stale original spec or the inaccurate drafted comment.
Updated value 13->8, effort 5->3 (creative uncertainty removed), intent_confidence 70->78 (own
session's judgment, per idempotency rule — intent_confidence is refinement-stage-owned).
