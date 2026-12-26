---
name: jengomail-attachment-download-missing-plus-iframe-sandbox-blocks-links-3020
description: JengoMail has no attachment-download capability anywhere in the stack, and separately its message iframe's empty sandbox blocks body hyperlinks from opening
metadata:
  type: project
---

Task 3020 ("I cannot open links in the mails, I only see the paperclip icon but no link to
open/download") refined two genuinely separate JengoMail bugs, only one of which is in scope
for that ticket.

**Bug A (in scope, matches the report's literal wording): attachment download does not exist
anywhere in the stack, not just a missing UI wire-up.**
- `frontend/src/MessageView.tsx` (~L44-48) renders each attachment as a plain
  `<span>📎 {fileName}</span>` — no `href`, `onClick`, or `<a download>`.
- `AttachmentDto` (`JengoMail.Api/Models/Dtos.cs` L32) carries only `FileName`/`ContentType`/
  `Size` — no id, no content.
- `JengoMail.Api/Controllers/MailController.cs` has exactly 4 routes (folders, messages,
  message, unified/messages) — no attachment/download route anywhere in the whole API surface
  (checked every controller in `JengoMail.Api/Controllers/*.cs`).
- `MailboxService.cs` (~L319, ~L593) already reads attachment *metadata* from IMAP via
  MimeKit's `BodyStructure`, but never fetches the actual MIME part bytes.
- Fix needs: a stable per-attachment identifier, a service method to fetch the MIME part bytes
  by that id, a download route, and a real frontend link/button.

**Bug B (found but scoped OUT, filed as a separate follow-up note, not fixed here): body
hyperlinks are real `<a href>` tags but trapped in a maximally-locked-down iframe.**
- `MessageView.tsx` (~L50): `<iframe sandbox="" srcDoc={message.htmlBody} .../>` — an empty
  `sandbox` attribute applies the FULL restriction set (no `allow-popups`, no
  `allow-top-navigation`). Any `target="_blank"` link (the overwhelming majority of real-world
  email HTML) is silently blocked from opening a new tab; nothing visibly happens on click.
- `HtmlImageShield.cs` (`MailController.cs` L70-79) is the only HTML post-processing step and
  only touches `<img>` tags/trackers — it never adds `target`/`rel` to `<a>` tags. No DOMPurify
  or other sanitizer exists in the frontend at all.
- A user complaint phrased as "cannot open links in the mails" can describe EITHER bug (or
  both) — the paperclip/attachment framing in the same sentence is what disambiguates toward
  Bug A. Don't assume a "can't open links" report is automatically about body hyperlinks.

**Why this matters for future JengoMail tickets:** a grep for the word "attachment" or
"paperclip" (literal text) will miss Bug A's actual UI marker, which is the 📎 emoji, not text —
search the emoji or the component name directly. And any future "attachment" or "link" bug
report on this repo should check BOTH of the above before assuming which one it is; they sit
two lines apart in the same file (`MessageView.tsx` L44-51) and are easy to conflate into one
ticket when they're actually independent fixes.

See also [[jengomail-drafts-folder-read-only-no-send-path-3009]] — that task independently
confirmed the same `MessageView.tsx` L19-54 region (including the attachment span) as
pure-read-only, corroborating this finding.
