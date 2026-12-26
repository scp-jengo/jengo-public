---
title: "Human says 'I don't see the attachment' on JengoWork — verify via the API before assuming data loss or re-uploading"
source: task 3617 (a client project, booking-systems inventory)
type: pattern
date_integrated: 2026-09-29
tags: [jengowork, taskmanager, attachments, pwa, human-feedback]
relevance_to_jengo: applies to any task where a human reports a previously-attached file is missing/invisible
---

# Human says "I don't see the attachment" on JengoWork — verify via the API before assuming data loss or re-uploading

## Core Claims

1. On task 3617, two prior sessions (implementation + review) each attached a PDF and both explicitly confirmed the attachment in their ClickUp comments. 12 days later the owner commented "i dont see the pdfs, they should be attached to this task?" — a plausible-looking "the work was lost/never really landed" signal.
2. Direct verification proved the opposite: `GET /api/items/{itemId}/attachments` listed both files with correct metadata, `GET /api/attachments/{id}` served each one with the correct `Content-Type: application/pdf`, correct size, and `file` confirmed both were genuine, uncorrupted, multi-page PDFs with real research content (not placeholders). The data was never lost.
3. The live deployed frontend bundle (`assets/index-*.js`) was also confirmed to contain the attachment-rendering code (`attachment-list` class, `/api/attachments/` links) — so this wasn't a stale-deploy-missing-feature case either (unlike some other JengoWork gaps).
4. TaskManager/JengoWork is a PWA (see `taskmanager-testing-failed-report-not-reproducible-pwa-cache-suspect-1550.md`) — a human's browser holding a cached pre-feature bundle is a known, already-documented failure mode for "I don't see X" reports on this specific app, and the most likely explanation here even though it couldn't be directly confirmed from the server side (no access to the owner's browser/service-worker state).

## Key Concepts

- **Two-step verification before trusting (or dismissing) a "can't see it" report**: (1) `GET /api/items/{itemId}/attachments` for existence, (2) `GET /api/attachments/{id}` with a `file`/content-type check for integrity. Both cheap, both conclusive about server-side state.
- **A live-bundle grep** (`curl` the deployed JS asset, grep for the feature's own CSS class or API path) rules out "stale deploy missing this feature entirely" cheaply, without needing to log in as the human or reproduce their exact browser state.

## Implications for Jengo

- Don't treat "I don't see X" as proof X was lost or never happened — verify the data independently first. Re-uploading/redoing the underlying work when the data was fine the whole time wastes effort and doesn't fix the actual (client-side) problem.
- When the server-side check comes back clean and the app is a known PWA, the correct response is: (a) give the human direct, workable links so they're unblocked regardless of any UI issue, (b) suggest the PWA-cache fix (fully close and reopen the tab, not just refresh), (c) don't guess further at frontend bugs without being able to reproduce them.
- For a deliverable a human is struggling to access via attachments specifically, inlining the actual content directly in the comment (not just re-linking) removes the dependency on attachment rendering entirely — the fastest way to actually unblock them.

## Connections to Existing Knowledge

- `taskmanager-testing-failed-report-not-reproducible-pwa-cache-suspect-1550.md` — the original PWA-cache-as-suspect finding for this exact app, a different symptom (CSS/layout) but the same underlying mechanism.

## Actionable Takeaways

- For any "can't see/find X" report on JengoWork, run the two-step attachment verification above before concluding anything is actually broken.
- Inline critical content directly in the ClickUp comment when a human has already reported trouble accessing an attachment once — don't rely on the same access path a second time.
