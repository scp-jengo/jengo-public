---
title: Generating a Word (.docx) document from Markdown, with LibreOffice as the verification tool
source: Task 891 (JengoWork board 22, Notaris & Testamenten)
type: discovery
date_integrated: 2026-09-09
tags: [docx, python-docx, libreoffice, markdown, office-document, jengowork-attachment]
relevance_to_jengo: recurring need on the notaris-testamenten repo (and any similar
  document-deliverable repo) — a human asks for a markdown concept document to be
  delivered as something openable in Word or OpenOffice, not just as a PDF.
---

# Generating a .docx from Markdown with python-docx + LibreOffice verification

## Core Claims

1. This orchestration host has no `pandoc` (confirmed absent, same as the earlier
   markdown→PDF investigations), but DOES have `python-docx` (1.2.0) installed with zero
   setup — `python -c "import docx"` succeeds cold. It also has a full LibreOffice install
   at `C:/Program Files/LibreOffice/program/soffice.exe`.
2. `python-docx` writes real Word-native `.docx` (OOXML) — there is no markdown-specific
   library needed; the pattern is to hand-parse the markdown into (heading/list/quote/
   paragraph) blocks and emit the equivalent `python-docx` API calls, the same
   hand-transcription approach documented for reportlab+PDF in
   `headless-markdown-to-pdf-reportlab-no-pandoc-2970.md`.
3. LibreOffice's headless CLI is the correct verification tool for a claim like "openable in
   Word or OpenOffice" — not just re-reading the file with `python-docx` (which only proves
   *python-docx* can parse its own output, not that a real Office application can):
   `"C:/Program Files/LibreOffice/program/soffice.exe" --headless --convert-to pdf --outdir <dir> <file>.docx`
   Exit code 0 plus a non-trivial output PDF is strong, real evidence the .docx is valid
   OOXML that a genuine Office-family application opens without error — this is the single
   most direct way to satisfy the VERIFICATION GATE for this class of task without a human
   in the loop.

## Architecture / Mechanism

Wrote `notaris-testamenten/scripts/md_to_docx.py`: groups markdown lines into logical blocks
first (headings `#`/`##`/`###`, `>` blockquote/note boxes, numbered/bulleted lists, `---`
rules, plain paragraphs), joining soft-wrapped continuation lines within each block before
emitting a single `python-docx` paragraph — critical, because naively emitting one
`document.add_paragraph()` per source *line* (rather than per logical block) produces a
document where every hand-wrapped line in the source markdown becomes its own visually
disjointed paragraph in Word. Blockquote/placeholder-note boxes get direct paragraph-format
styling (`left_indent` + `italic` runs) rather than a named Word style, since the content is
short-lived commentary, not a reusable document-wide style.

A common bug in this class of line-grouping parser: checking "does this line start with `>`"
unconditionally re-starts a new block on *every* line of a multi-line blockquote (each
wrapped line of a markdown blockquote is itself prefixed with `>`), instead of treating
consecutive `>`-prefixed lines as one continuing block. Fix: only start a new quote block when
the current buffer isn't already a quote block; otherwise append.

## Implications for Jengo

- Console output showing `�` in place of `—`/`§` when `print()`-ing extracted docx text is a
  Windows `cp1252` stdout *display* artifact, not real corruption — confirmed by writing the
  same string to a UTF-8 file and reading it back correctly. Don't diagnose a real encoding
  bug from a raw `print()` in this shell; write to a UTF-8 file (or `io.TextIOWrapper` stdout)
  before trusting what you see.
- For a `documenten/`-style deliverable repo, deliver the `.docx` both ways: (a) commit it to
  the repo alongside its markdown source (it's a versioned project artifact, same as the .md),
  and (b) also attach it directly to the JengoWork task via `POST /api/items/{taskId}/attachments`
  (see `jengowork-f24-evidence-gate-wrong-attachment-endpoint-459.md` for the endpoint shape)
  so the human doesn't have to open the PR just to get the file.
- The converter script itself is reusable across every document in a `documenten/`-style repo
  (same markdown conventions repeat across sibling files) — write it generically once rather
  than one-off per document.

## Connections to Existing Knowledge

- `headless-markdown-to-pdf-reportlab-no-pandoc-2970.md` — the PDF-output sibling of this
  pattern; same "no pandoc, hand-transcribe with the installed native-Python library" logic,
  different target format and different verification tool (PyMuPDF render-back there vs.
  LibreOffice headless round-trip here).
- `jengowork-f24-evidence-gate-wrong-attachment-endpoint-459.md` — the
  `POST /api/items/{id}/attachments` endpoint shape used to attach the generated file directly
  to the task.

## Actionable Takeaways

- When a task asks for "a Word/Office document" (not just "a PDF"), reach for `python-docx`
  first — it's already installed, and its output is real Word format (unlike a PDF, which
  Word can only *view*, not natively edit as a `.docx`).
- Use LibreOffice's headless `--convert-to pdf` round-trip as the VERIFICATION GATE evidence
  for "this file is genuinely openable in Word/OpenOffice" — cite the exit code and the
  resulting PDF's existence/size in the ClickUp comment, not just "python-docx could read it
  back."

## Update 2026-09-09 (task 891, review session) — invoking soffice.exe via the Bash tool with
## a POSIX-style path produces a FALSE "source file could not be loaded" failure; not real
## corruption

Reviewing PR #4 (this same task's docx follow-up), re-running the implementer's own claimed
LibreOffice verification independently: `"/c/Program Files/LibreOffice/program/soffice.exe"
--headless --convert-to pdf --outdir /tmp/docx_verify /c/projects/notaris-testamenten/
documenten/testament-example.docx` (via the Bash tool) failed with `Error: source file could
not be loaded`, exit code 1 — directly contradicting the PR's own stated verification and
looking, at first glance, like the implementer's claim was false or the file got corrupted
in transit (a real, known risk for binary files in a repo with `core.autocrlf=true` and no
`.gitattributes` marking `.docx` as binary — worth checking `git config core.autocrlf` +
`git check-attr -a <file>` on any repo hitting this, since git's own auto-binary-detection
heuristic isn't a substitute for an explicit `.gitattributes` `binary` rule).

That corruption theory turned out to be a red herring here: re-running the EXACT SAME file
via the **PowerShell** tool with native Windows-style paths (`C:\projects\...`,
`C:\temp\docx_verify2`) succeeded immediately (exit 0, valid PDF produced) — and a THIRD
attempt confirmed the actual variable: invoking `soffice.exe` from the **Bash tool** but with
the input/outdir arguments written as **quoted native Windows paths**
(`'C:\projects\notaris-testamenten\documenten\testament-example.docx'`) instead of MSYS
POSIX-style paths (`/c/projects/...`) also succeeded on the first try. `soffice.exe` is a
native Win32 binary; Git Bash/MSYS only auto-translates POSIX-style paths for
programs it recognizes as MSYS-aware, and silently fails to do so for this binary — the
result is not a shell error but a wrong path silently reaching the program, which LibreOffice
reports as "source file could not be loaded" (identical wording to genuine file corruption or
a missing file, giving zero signal about which cause is real).

**Takeaway:** when verifying a binary Office artifact with `soffice.exe --headless
--convert-to ...` from this host, always pass native Windows-style paths (`C:\...`), either by
running the check through the **PowerShell** tool, or by quoting Windows-style paths inside a
Bash tool call — never a bare `/c/...` MSYS path. Before concluding a `.docx`/`.xlsx`/etc. is
corrupted from a LibreOffice "source file could not be loaded" error, retry with the
alternate path style/tool FIRST — this false negative can otherwise cause a reviewer to wrongly
distrust (or bounce back to `todo`) a perfectly valid, already-correctly-verified PR.
