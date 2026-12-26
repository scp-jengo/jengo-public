---
title: Sourcing legal-document facts from passport-photo task attachments (not text comments)
source: task 891 round 4 (JengoWork board 22, Notaris & Testamenten), 2026-09-18
type: pattern
date_integrated: 2026-09-18
tags: [notaris-testamenten, attachments, ocr, legal-documents, anti-hallucination]
relevance_to_jengo: applies to any future round on this board (892, 895, etc.) where a human supplies personal/legal data as an uploaded photo rather than typed comment text
---

# Sourcing legal-document facts from passport-photo attachments

## Core Claim

On this board, the personal data a testament needs is sometimes supplied as an
**image attachment** (a photographed passport bio-page) rather than typed comment text.
The Read tool can view these directly — no OCR library needed — but two things need
explicit discipline to stay consistent with this repo's "no fabricated personal data"
rule (the task's own Done-when item):

1. **Only transcribe fields that are actually printed and legible on the passport bio
   page** (surname, given names, nationality, DoB, sex, place of birth, issue/expiry
   dates). A passport never carries a home address — don't infer or guess one from
   context (e.g. assuming a family member shares the testator's address); leave it
   as the same `____ (nog in te vullen)` placeholder convention the rest of the document
   already uses.
2. **A task comment's own spelling of a name is not authoritative if a passport image is
   later attached with a different spelling.** Here, one spelling had been used throughout
   the document and every task comment for weeks; the passport itself printed a slightly
   different one. Don't silently rename every occurrence (that's a bigger, riskier edit
   than the task asked for and risks introducing a NEW inconsistency if missed anywhere):
   add a short flagged note next to the first occurrence stating the discrepancy and that
   the notary must confirm the officially registered spelling before the deed is drawn up.

## Mechanism

- Attachments list: `GET /api/items/{itemId}/attachments` (not the ClickUp-v2 shape).
- Download a specific version: `GET /api/attachments/{id}` (the numeric id from
  `latest.id` or an entry in `olderVersions`).
- When a task references "the three versions of the image" (ambiguous — could mean 3
  edits of one image, or 3 different images), check `olderVersions` count and download
  ALL versions before assuming — here it turned out to be 3 *different people's*
  passports (testator and family members), not 3 edits of one.
- After editing, re-upload the regenerated `.pdf`/`.docx` via
  `POST /api/items/{itemId}/attachments` (multipart `file=@path`) so a human who opens
  "the attachment" on the task sees the current version, not a stale one — this board has
  an already-documented false-regression failure mode when this step is skipped (see
  [[clickup-attachment-predates-later-pr-round-false-regression-891]]).

## Connections

- [[clickup-attachment-predates-later-pr-round-false-regression-891]] — the stale-
  attachment complaint this same task hit in round 2; this round proactively re-uploaded
  fresh PDFs to avoid a repeat.
- [[seo-god-github-cli-all-accounts-revoked-746]] — vault entry
  (personal GitHub token) still works for this repo; `gh` keyring accounts
  are still dead host-wide as of 2026-09-18.

## Actionable Takeaways

- For any future notaris-testamenten task (892, or a new round on 891/895) where a human
  attaches a photo instead of typing data in a comment: view the attachment directly,
  transcribe only what's printed, never infer an address/detail the document type doesn't
  carry, and flag (don't silently resolve) any spelling/naming conflict against what the
  document already uses.
- Re-upload regenerated PDFs/docx as fresh attachments every time the underlying content
  changes, immediately, in the same session — don't rely on the PR link alone.
