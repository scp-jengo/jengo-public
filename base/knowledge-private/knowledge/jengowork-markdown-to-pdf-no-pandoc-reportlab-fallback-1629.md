---
title: No pandoc/weasyprint/wkhtmltopdf on this host — reportlab is the working MD-to-PDF fallback
source: JengoWork task 1629 (a client Insights, "Decide payments: WooCommerce vs existing Stripe integration")
type: discovery
date_integrated: 2026-09-07
tags: [jengowork, pdf, reportlab, deliverable, attachments, tooling]
relevance_to_jengo: gives every future "attach a PDF to this task" ask a known-working, zero-install recipe instead of re-probing for missing converters each time
---

# Markdown-to-PDF on this host: reportlab, not pandoc

## Core Claims
1. This orchestration host has none of the usual markdown/HTML-to-PDF converters
   pre-installed: no `pandoc` binary on PATH, and `python -c "import weasyprint"`,
   `import xhtml2pdf`, `import pdfkit`, `import fpdf` all fail with
   `ModuleNotFoundError`. A session that assumes one of these exists (a reasonable
   assumption — they're the standard choices) wastes a round-trip discovering none
   are there.
2. `reportlab` (5.0.0) IS pre-installed, along with the pure-python `markdown`
   library (3.10.3) — but `markdown` alone only gets you to an HTML string;
   reportlab's Platypus API (`SimpleDocTemplate`, `Paragraph`, `ListFlowable`,
   `ListItem`) has no built-in HTML/Markdown importer, so there's no one-liner.
3. For a simple, structurally-flat document (title `#`, section headers `##`,
   bullet lists `-`/`*`, **bold** and `` `code` `` inline spans, plain paragraphs —
   i.e. most agent-written recommendation/report docs), a ~50-line hand-rolled
   line-by-line parser feeding `Paragraph`/`ListFlowable` flowables is faster to
   write and more reliable than trying to install a missing package on a shared
   host. Full working script used for this task:
   `C:\temp\md_to_pdf_1629.py` (regex-based inline bold/code → reportlab markup,
   `#`/`##` → title/heading styles, `-`/`*` lines buffered into a `ListFlowable`).
4. Reportlab's base-14 fonts (Helvetica etc.) use WinAnsiEncoding by default and
   render an em-dash (`—`, U+2014) correctly in the actual PDF — a garbled `�` only
   showed up when *printing extracted text back to a cp1252 Windows console*, not
   in the PDF content itself. Verify PDF correctness by extracting text with
   `pypdf`/`PyPDF2` and writing it to a UTF-8 file (or checking for the specific
   unicode character with `'\u2014' in text`), never by eyeballing a console
   `print()` of extracted text on this host — the console's own cp1252 codec will
   misrepresent perfectly good PDF content as mojibake and cause a false "this
   render is broken" conclusion.

## Key Concepts
- **Don't assume a converter binary/package exists — probe cheaply, once, for all
  the usual suspects in a single batch of `python -c "import X"` / `where X`
  calls**, then pick whichever succeeds rather than serially trying and failing
  one at a time.
- **A hand-rolled flat-markdown parser is proportionate** for the kind of document
  Jengo actually produces for these tasks (a recommendation, a report, a
  comparison) — no need for a general Markdown-to-PDF pipeline when the source
  document's own structure is simple and fully under the agent's control (it's a
  file Jengo itself wrote).
- **Console encoding artifacts are not PDF content bugs.** This host's Python
  default stdout codec is cp1252; any check that needs true unicode fidelity
  (em-dashes, curly quotes, accented names) must write to a file with an explicit
  `encoding="utf-8"` and either read it back with a text tool or grep for the
  specific character, not rely on a terminal `print()`.

## Implications for Jengo
- Any future task whose deliverable is "write X up and attach it as a PDF" (a
  frequent JengoWork ask when a human wants something outside the ClickUp comment
  thread) can skip straight to the reportlab approach instead of re-discovering
  that pandoc/weasyprint/wkhtmltopdf are absent.
- The correct upload route remains
  `POST /api/items/{itemId}/attachments` (form field `file`) — see
  [[jengowork-f24-evidence-gate-wrong-attachment-endpoint-459]] and
  [[jengowork-attachment-upload-endpoint-and-e-drive-blocked-new-content-1082]] for
  the endpoint's full history/confirmation. This doc only adds the missing
  "how do I even produce the PDF" half of that workflow.

## Connections to Existing Knowledge
- [[jengowork-f24-evidence-gate-wrong-attachment-endpoint-459]] — the attachment
  upload route this task's PDF was posted through (confirmed still working,
  HTTP 200, GET-readback-verified, on 2026-09-07 — the [F2.4] gate bug this doc
  tracks is separately confirmed closed as of 2026-08-25/26).
- [[jengowork-attachment-upload-endpoint-and-e-drive-blocked-new-content-1082]] —
  prior confirmation of the same endpoint for binary/image files, not just PDF.

## Actionable Takeaways
- Probe for pandoc/weasyprint/xhtml2pdf/pdfkit/fpdf once, in parallel; if all
  absent, use reportlab's Platypus API directly rather than trying to `pip
  install` anything on a shared host.
- Verify PDF text fidelity via `pypdf`/`PyPDF2` extraction written to a UTF-8
  file, not via a console `print()` on this host (cp1252 stdout will show
  mojibake for real, correctly-encoded PDF content).
