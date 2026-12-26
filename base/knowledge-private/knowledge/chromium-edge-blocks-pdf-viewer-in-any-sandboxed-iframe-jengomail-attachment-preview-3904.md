---
title: Chromium/Edge block the built-in PDF viewer in ANY sandboxed iframe - "PDF in a sandboxed container" is not achievable; compensate server-side (JengoMail 3904)
source: JengoWork task 3904 (board 37), PR #61 <github-org>/jengomail
type: discovery
date_integrated: 2026-09-30
tags: [jengomail, pdf, iframe-sandbox, csp, attachments, playwright, edge]
relevance_to_jengo: Any ticket that says "render untrusted PDFs in a sandboxed iframe" cannot be met literally in Chrome/Edge; this records the measurement and the safe design that shipped.
---

# PDF preview cannot live in a sandboxed iframe (Chromium/Edge)

## Measured (Edge via Playwright `channel="msedge"`, same PDF, same headers)

| container | result |
|---|---|
| `<iframe sandbox="">` | blocked-page icon, nothing rendered |
| `sandbox="allow-scripts"` | blocked |
| `sandbox="allow-same-origin"` / `allow-same-origin allow-scripts` / `+allow-popups allow-downloads` | blocked |
| `<iframe>` (no sandbox) and `<object type=application/pdf>` | viewer renders |

So the task text "images and PDF, rendered in a sandboxed container" is only literally possible for images (an
`<img>` is inert; never serve SVG). A CSP `sandbox` directive on the PDF response blocks the viewer the same way.

## Design that shipped (JengoMail `GET /api/accounts/{id}/attachment/preview`)

- Server decides the type from the **bytes** (PNG/JPEG/GIF/WebP magic numbers; `%PDF-` within the first 1024 bytes),
  ignoring the sender's label; anything else = 415 and stays on the download-only endpoint. No SVG.
- Inline responses: `Content-Disposition: inline`, `X-Content-Type-Options: nosniff`, CSP `default-src 'none'`
  (+ `sandbox` for images, omitted for PDF). The PDF frame has no `sandbox` attribute and `referrerpolicy=no-referrer`.
- Surface the deviation in the PR and the task comment and name the one-line opt-out (drop the `pdf` branch of
  `previewKindOf`), instead of silently ignoring the acceptance wording.

## Verification traps hit

- Playwright's default **headless shell has no PDF viewer**: a PDF pane looks blank there whether or not your markup is
  right. Use `channel="msedge"` (Edge is installed on this host) or `channel="chromium"` (new headless) to see it.
  A crude "is anything rendered" check: count distinct sampled colours in the screenshot (blocked page ~22, viewer ~91).
- Mock only the IMAP-backed endpoints (`/threads`, `/thread`, `/message`, `/folders`) - the mail list uses **threads**,
  not `/messages`, so mocking `/messages` alone leaves the list at a 500.
- `MailboxService.GetAttachmentAsync` was non-virtual; making it `virtual` is what lets a controller test stub the bytes.

## Connections
[[jengomail-attachment-download-only-by-design-plus-compose-has-zero-upload-3904]] (why download stayed the default),
[[jengomail-compose-attachments-3905-outbox-side-table-not-parametersjson-plus-hybrid-playwright]] (the hybrid
real-backend + page.route recipe reused here),
[[jengomail-iframe-sandbox-popup-link-shield-plus-mailview-autoexpand-playwright-gotcha-3652]] (the mail body iframe sandbox).
