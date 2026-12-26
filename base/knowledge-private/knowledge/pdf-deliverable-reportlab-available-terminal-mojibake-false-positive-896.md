---
title: PDF deliverables on this host — reportlab is the working tool, terminal garbling of extracted text is not a real defect
source: JengoWork task 896 (notaris-testamenten, "systeemvoorstel meeting-assistent")
type: discovery
date_integrated: 2026-08-30
tags: [pdf, reportlab, tooling, jengowork, attachments, verification]
relevance_to_jengo: a task can require a PDF deliverable even though the repo/task is document-only; this host has one working PDF-generation library and one easy way to falsely conclude a generated PDF is corrupted
---

# PDF deliverables on this host

## Core Claims

1. This orchestration host has **no `pandoc`**, **no `weasyprint`**, **no `fpdf`** — but
   **`reportlab`** (Python) is already installed and works end-to-end for markdown-shaped
   documents converted to PDF via `reportlab.platypus` (`SimpleDocTemplate`, `Paragraph`,
   `ListFlowable`). Checked all four via `python -c "import X"` before assuming a PDF ask needs a
   new dependency install.
2. `pypdf` (for verifying generated PDF content) is **not** preinstalled, but `pip install
   --quiet pypdf` works without issue on this host — cheap enough to just install when a
   generated PDF needs a correctness check.
3. **False-positive trap**: printing `pypdf`'s `extract_text()` output directly to this Bash
   tool's terminal renders Dutch diacritics (`ë`, `é`) and em-dashes (`—`) as the Unicode
   replacement character `�` — this looks exactly like a real font/encoding defect in the PDF
   (the classic "mojibake" symptom), but it is purely a terminal/codepage display artifact. The
   underlying Python string and the PDF's actual rendered content are both correct.
4. Fix for verifying correctly: write the extracted text to a file with **explicit
   `encoding='utf-8'`** and read it back with the `Read` tool (not by printing to the Bash
   terminal) — the same extracted string then displays every accented character and em-dash
   correctly. Confirmed on the same extraction, same PDF, same session: terminal print showed
   `cli�nt`, `��n`, file+Read showed `cliënt`, `één`.

## Why This Matters

A task whose Done-when criteria only mention a markdown file + PR can still carry an
**independent, later human comment** demanding a different deliverable *format and destination*
(here: "dit moet als pdf worden gemaakt en dan worden bijgevoegd aan de taak" — posted by the owner
two days after the task was created, never folded back into the task's own Done-when list). This
is not automatically a `needs input` blocker — when the human's ask is additive (a PDF alongside
the markdown, not instead of it) and each half maps to a distinct destination already described
elsewhere in the ask (PDF → task attachment, markdown → repo/PR), doing both is the correct
default, and it costs one script and one extra API call, not a re-scoping conversation.

Without the terminal-print false positive fix, a from-scratch PDF verification pass on this host
could easily misdiagnose a **correctly rendered, correctly encoded PDF** as broken output and
either discard working code or falsely report a defect to the human. This is exactly the kind of
gap the VERIFICATION GATE is meant to catch — verifying wrong is worse than not verifying,
because it produces false confidence in either direction.

## Practical Recipe (for a future markdown → PDF deliverable task on this host)

1. `python -c "import reportlab"` — if it succeeds, use it; don't reach for `pandoc`/`wkhtmltopdf`
   install attempts first.
2. Parse the markdown by hand for simple documents (headers `#`/`##`, `**bold**`, `*italic*`,
   `- bullet` lines) into `reportlab.platypus` flowables — no external markdown-to-PDF library is
   needed for a short proposal-style document.
3. To verify: `pip install --quiet pypdf`, extract text, **write it to a UTF-8 file**, then read
   that file with the `Read` tool. Never trust a Bash-terminal `print()` of extracted PDF text
   for a non-ASCII-heavy document — a garbled console dump proves nothing about the PDF itself.
4. If the task's own comment specifies a PDF's destination (e.g. "attached to the task", not "in
   the repo"), honor that literally — don't also commit the PDF binary into git unless asked, and
   don't skip generating the markdown deliverable the task's Done-when list already requires.

## Connections to Existing Knowledge

- [[jengowork-f24-evidence-gate-wrong-attachment-endpoint-459]] — same native attachment route
  (`POST /api/items/{itemId}/attachments`, form field `file`) used here for a real deliverable
  attachment, not an F2.4 evidence-gate upload. Confirms the route works for arbitrary file
  uploads generally, not only the gate's own auto-upload mechanism.
- [[stalled-design-decision-gate-resolve-with-documented-default-749]] — same "reversible
  additive default beats re-asking" reasoning pattern applied here to a deliverable-format
  question rather than a design/architecture question.

## Actionable Takeaways

- Default tool for markdown→PDF on this host: `reportlab`, hand-rolled flowable parsing.
- Default verification tool: `pypdf` (install on demand), always file-mediated, never
  terminal-printed, when the content has non-ASCII characters.
