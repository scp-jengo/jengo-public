# Legal Platform 3768 (client portal): a POC portal already exists, "messaging" is the real gap

**Date:** 2026-09-20 - **Task:** 3768 (JengoWork board 70), refined to `refined`, value 34 / effort 21 / intent_confidence 60.
**Related:** [[legal-platform-board70-roadmap-repo-state-and-mangled-path-3765]], [[legal-platform-auth-roles-3762-lango-is-not-an-idp-iam-now-has-consumer]], [[legal-platform-doc-intake-ocr-3764-no-tesseract-no-upload-limits]], [[legal-platform-email-intake-3770-vault-is-shared-inbox-and-shared-channel-service]]

## What the code said (develop, 60eede8)

The ticket was five Dutch bullets that read greenfield, but `app/main.py` already has a client portal POC:
`/portal`, `/portal/zaak/{id}` (own dossiers, open points, uploads, notary messages, released documents),
`/api/portal/upload`, `/api/client/document/{id}`. So the spec is "productize and close the gaps", not "build".

Gaps found, each turned into a Done-when box:

1. **No client-to-staff messaging.** `/api/portal/chat` is the AI intake chat (streams GPT, saves to `chat_berichten`
   as rol `client`/`ai`). The notary can post to a dossier (`rol='notaris'`, shown read-only in `portal_zaak.html`),
   but a client cannot write to the office. Same table name, different meaning: do not assume "chat_berichten exists"
   means messaging exists. Spec adds a dossier-scoped two-way message table with unread counts.
2. **"PDF" is an HTML print page** (`_render_print_page`), not a PDF. 3765 supplies real PDFs; the portal only serves
   documents staff released (`doc_versies.status='definitief'`).
3. **Uploads:** no validation yet, and a client cannot download their own file again; the spec adds validation and owner checks on client routes.
5. **PWA:** only a viewport meta tag; no manifest, no service worker.
6. **No outbound e-mail anywhere** (even `/verify/{token}` just returns the link in the JSON). So notification
   e-mails were scoped out and pointed at the 3770 mail path instead of inventing a second sender.

## Judgement calls (recorded in the confidence comment, not escalated)

Clients see only documents staff explicitly release; PWA = installable + offline notice only, never cache legal case
data; ID-document encryption at rest / retention left as an explicit open point. Predecessor chain 3761 -> 3762 ->
3763 named as HARD PREDECESSORS in the first Done-when box, so it stays `refined` instead of `needs input`.

## Process notes

- `rm` on a drive-root path (`C:/x.json`) is blocked by the Bash tool as a "dangerous rm"; write scratch files into a
  task-named subdirectory of the working dir instead (also what the Write tool needs).
- `python C:\\path\\tool.py` from the Bash tool loses its backslashes (`C:\jengo\projects\projectsjengo...`); `cd` to
  the tools dir and use a relative `python tools/vault-api.py get taskmanager`.
- 2446-char description with a length assert in the builder script passed first try after one trim from 2566; draft
  to <= 2300 up front for five-area tickets.

## Reuse

For any board-70 ticket: grep `app/main.py` and `app/templates/` on `develop` for the ticket's noun before writing a
greenfield spec; this repo's POC already holds a rough version of most roadmap items.
