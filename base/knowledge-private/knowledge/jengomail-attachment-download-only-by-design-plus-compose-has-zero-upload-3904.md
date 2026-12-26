---
name: jengomail-attachment-download-only-by-design-plus-compose-has-zero-upload-3904
description: JengoMail attachment download (shipped, task 3020) is deliberately download-only for security, never inline; Compose has zero attachment-upload support at all, a separate and much larger gap
metadata:
  type: project
---

Refining task 3904 ("I cant open attachments... i also want to be able to remove or upload
another one") surfaced the CURRENT state of JengoMail's attachment stack, one layer past
[[jengomail-attachment-download-missing-plus-iframe-sandbox-blocks-links-3020]] (which
documented attachment download not existing at all, pre-fix).

**State as of 2026-09-22 (post task 3020, PR #16, commit f82d51a):**

- Read view (`frontend/src/MessageView.tsx:66-86`) now renders attachments as `<a download>`
  chips wired to `GET /api/accounts/{accountId}/attachment?...` (`MailController.cs:111-124`).
  This IS a real, working download - but it is deliberately download-only, not a missing
  wire-up. The code comment at `MailController.cs:107-109` states the reasoning explicitly:
  mail attachments are untrusted content, so the server never lets the browser render them
  inline on its own origin (`Content-Disposition: attachment` forces this regardless of
  content-type). No `onClick`/`onDoubleClick` inline-preview handler exists anywhere in
  `frontend/src` (confirmed by grep).
- Compose (`frontend/src/ComposeModal.tsx`) has ZERO attachment-related code - no attach
  button, no file input, nothing. The `compose-send` API (`frontend/src/api.ts:136-139`)
  takes no attachment field, and no multipart-upload endpoint exists anywhere in
  `JengoMail.Api`. This is a known, explicitly-flagged gap, not an oversight: task 3009's
  commit message and `AGENT_PROGRESS.md:257-261` both state outgoing-attachment support is
  out of scope for the whole send/compose pipeline, including the unmerged 1460-era work.
  `DraftEditor.tsx:56-59` (editing an IMAP draft) renders existing draft attachments as
  inert, non-removable `<span>` chips with a tooltip saying they won't be sent along.

**Why this matters for future tickets:** a bug report phrased as one sentence ("view inline"
+ "remove or upload another one") can bundle two independent asks with very different effort:
adding an inline preview to the EXISTING download endpoint (needs a new safelisted
`Content-Disposition: inline` path for images/PDF, respecting the existing security
decision - moderate effort) vs. building outgoing-attachment support in Compose from
scratch (upload UI, remove-before-send UI, multipart endpoint, SMTP MIME attachment
building, outbox/scheduled-send wiring - substantially larger, cross-cutting). Refining
both into one ticket would force either an inflated effort estimate or a Done-when list a
TODO-dispatch agent could half-complete and still look "done." Resolution: split into two
sibling tasks during refinement (3904 = inline preview, 3905 = Compose attach/remove),
linked via comments - same pattern as the earlier `[Onboarding access 1442 split into 1493,
1496]` precedent, applied here to a single-ticket bug report rather than a roadmap item.

**Reusable design pointers for whoever implements 3904:** the sandboxed-iframe pattern
already used for message bodies (`MessageView.tsx:88`) and the shared
`.modal-backdrop`/`.modal` CSS pattern (used by `AddAccountModal.tsx`, `EditAccountModal.tsx`,
`TaskModal.tsx`, `ComposeModal.tsx`) are both directly reusable for a new attachment-preview
modal - no new UI library needed (frontend has none: React 19, no modal/lightbox deps).

See also [[jengomail-reply-window-no-quoted-text-shared-composemodal-3416]] for other
`ComposeModal.tsx` gaps in the same shared component.
