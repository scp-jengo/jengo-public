---
title: A backlog-status JengoWork task can already be far along on a non-code deliverable — check the comment thread for a directly actionable human ask before drafting a spec; headless Edge prints HTML to PDF for attachments
source: JengoWork task 589 ([F3.2] AI-Werkteam algemene voorwaarden + verwerkersovereenkomst), 2026-09-07
type: pattern
date_integrated: 2026-09-07
tags: [jengowork, refinement, low-end-blind-spot, pdf, headless-browser, legal-docs]
relevance_to_jengo: Extends the existing "low-end blind spot" refinement guard (a task can sit at a low-orderindex status like `backlog` while real substantive work already happened) to NON-code deliverables, where there is no PR to `gh pr view`/`git merge-base` against — the equivalent verification is reading the artifact's own repo (README as living status doc) plus the comment thread. Also captures a reusable zero-install technique for producing PDFs from HTML for ClickUp/JengoWork attachments.
---

# Backlog task already substantially done outside the tracker (legal-doc case) + headless-Edge PDF trick

## Core Claims

1. A JengoWork task dispatched as `BACKLOG` (needing refinement) can, on inspection, already have
   a complete Problem/Solution/Done-when/How-to-test spec, `value`/`effort` already set, AND
   real deliverables built and verified in a prior session — while its status field still literally
   reads `backlog`. The existing "low-end blind spot" guidance (verify via `gh pr view` +
   `git merge-base --is-ancestor`) assumes a code change with a PR; it has no instruction for a
   non-code artifact.
2. For a non-code artifact (here: two legal documents as static HTML files in their own repo,
   `C:/projects/ai-werkteam-legal`), the equivalent of "check the PR" is: (a) read the artifact
   repo's own README/status doc if one exists — it's often kept as a living status record by the
   same agent that built the artifact, including a changelog of which open items got resolved
   and when; (b) read the full ClickUp/JengoWork comment thread — a same-thread human reply can
   contain a direct, immediately actionable request (here: "add these as PDF so I can review
   them") that has nothing to do with spec-drafting and should be executed directly rather than
   refined around.
3. `msedge.exe --headless --disable-gpu --no-sandbox --print-to-pdf="<out.pdf>" "file:///<path>.html"`
   reliably converts a static HTML+CSS document (relative `<link>` to a same-directory stylesheet
   resolves fine under `file://`) to a paginated PDF, with zero package installs, on any Windows
   host that has Edge (which this host does, at
   `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`). Two harmless stderr lines
   (`Edge LLM: Not supported on non Desktop SKU`, a task-manager fallback-provider warning) do not
   indicate failure — check for the `N bytes written to file <path>` line instead.
4. JengoWork's real attachment endpoint is `POST /api/items/{itemId}/attachments` (multipart
   `file=@path`, `-F`) — already documented elsewhere in this knowledge base, re-confirmed here
   for a `.pdf` content type specifically. Re-GET the same URL afterward; the response is a plain
   array of `{id, fileName, contentType, sizeBytes, uploadedUtc}`, no wrapper object.
5. When a task's real remaining blockers are OTHER named task IDs that are themselves unresolved
   (here: task 598's uitvoer-machine decision, still `someday`; task 588's onboarding-draaiboek,
   still `someday` with no content) plus a human sign-off step that has now been actioned, the
   most accurate agent-settable resting status is `blocked` (orderindex 5 on this list, distinct
   from `someday`/`needs input`) — it matches the description's own "Technical notes" framing
   ("Blocked by X and Y") more precisely than leaving it at `backlog` or bouncing to `needs input`
   (there is no genuine either/or question here, just external dependencies).

## Key Concepts

- **Low-end blind spot (non-code variant):** the existing knowledge doc
  (`backlog-livestatus-guard-low-end-blind-spot-status-collapsed-to-backlog.md`) frames this purely
  around PR verification. This case shows the same status/reality mismatch occurring for a task
  whose "how to test" is explicitly "Manual only — no code" — the artifact repo's README and the
  comment thread are the verification substrate instead of `gh pr view`.
- **Comment-thread action request vs. spec gap:** not every comment on a `backlog`-status task is
  feedback on the SPEC. A comment from the requester can be an operational ask ("attach these as
  PDF") that is answerable immediately with available tools, independent of whether the task's
  Problem/Solution/Done-when text itself needs any editing at all.

## Architecture / Mechanism

Sequence used this session: GET task → GET comments (found the human's PDF request as the latest
comment) → read the artifact repo's README (found a maintained status/changelog section naming
exactly which open items remain and which task IDs gate them) → cross-checked those gating task
IDs live (both still `someday`) → rendered both HTML files to PDF via headless Edge → uploaded via
the real attachments endpoint → re-GET to confirm → posted one plain-language ClickUp comment
naming what was attached and what's still blocking → set `intent_confidence` + status `blocked`
in one PUT.

## Implications for Jengo

- Before drafting any Problem/Solution/Done-when spec for a `backlog` task, check whether the
  task already has one (and already has `value`/`effort` set) — if so, the refinement work is
  likely already done, and the real gap is probably a stale status or an unactioned comment, not
  missing content.
- For any artifact repo referenced from a task's description/comments, read its own top-level
  README before assuming ClickUp/JengoWork is the sole source of status truth — some agents
  maintain a parallel living changelog there specifically so a differently-scoped session doesn't
  have to re-derive history from git log alone.
- Headless Edge print-to-PDF is now a confirmed zero-install fallback for "attach this HTML
  document as a PDF" tasks on this host, alongside the already-documented PyMuPDF (PDF→PNG
  render-for-verification) and reportlab (build a PDF from scratch for a decision-proposal)
  patterns — three different PDF needs, three different tools, none requiring installation.

## Connections to Existing Knowledge

- `knowledge/backlog-livestatus-guard-low-end-blind-spot-status-collapsed-to-backlog.md` — the
  code/PR-based version of this same status-vs-reality mismatch; this doc is its non-code sibling.
- `knowledge/headless-verify-pdf-visual-via-console-harness-pymupdf-render-1304.md` — PDF→PNG
  rendering for verification (the opposite direction: reading a PDF, not producing one).
- Refinement procedure's `/api/items/{itemId}/attachments` note (decision-proposal PDF path) —
  same endpoint, different producer (reportlab there, headless Edge here).

## Actionable Takeaways

- On any future non-code (legal/content/ops-document) `backlog` task: check for an artifact repo
  first, read its README, and treat a same-thread human reply as a potential direct action item
  before writing a fresh spec.
- Reach for `msedge.exe --headless --print-to-pdf` whenever a task needs an existing HTML/CSS
  document turned into a PDF attachment — no new tooling to install, works from a `file://` URL.

## Update 2026-09-30 (task 589, second round)

1. **Status regressed from `blocked` back to `todo` between the two rounds with no comment
   explaining why.** The 2026-09-07 session PUT status to `blocked`; by 2026-09-30 the live
   status was `todo` again, and the task had been dispatched as a fresh TODO item. Neither the
   comment thread nor the task metadata shows who/what changed it back — could be an un-actuated
   PUT (the same failure class documented elsewhere in this knowledge base for watchdog status
   recommendations) or a deliberate human reset to re-surface the task. Two new the owner comments
   arrived in between (2026-09-27 asking to reprioritize and confirm whether legal counsel is
   needed; 2026-09-30 asking directly to "write the concept documents and attach them to this
   task") — the second one is actionable even though the documents already existed and were
   already attached, because it was reasonable to treat it as "make sure this is current," not
   "this never happened."
2. **Headless Chromium (Python `playwright`, same engine family as the `msedge.exe
   --print-to-pdf` trick above) cannot render the ❗ (U+2757) emoji glyph on this host — it
   prints as a blank/tofu thin vertical bar in both a `page.screenshot()` PNG and a
   `page.pdf()` export, with no warning or error anywhere.** This is a genuinely new,
   non-obvious gotcha not covered by the original `msedge.exe` note (untested there for emoji,
   but likely the same underlying Chromium/font-fallback issue since both are Chromium-based).
   Confirmed by rendering the same HTML before/after: the `❗ OPEN` marker on the AVG-datamap's
   open row rendered as an unreadable glyph in both the PNG screenshot and the extracted PDF
   text stayed correct (`fitz`/PyMuPDF text extraction still returned the Unicode character
   correctly — the failure is purely in RENDERING, not in the underlying text/encoding).
   **Fix:** for any legal/professional document meant to print correctly, avoid relying on an
   emoji glyph to carry meaning — use a plain-text marker (`<strong>[OPEN]</strong>`) combined
   with an existing CSS background-color class for visual distinction instead. A screenshot
   check (`page.screenshot()` on the actual rendered page, not just a PyMuPDF text-extraction
   check) is what catches this — text-extraction verification alone (checking the PDF's
   extracted text contains the expected string) is NOT sufficient to confirm PDF content
   renders correctly for a human reader; it only proves the text is present in the PDF's
   content stream, not that it's visually legible.
3. **Python's `playwright` package (`from playwright.sync_api import sync_playwright`,
   `page.pdf(format="A4", print_background=True, margin={...})`) is a viable alternative to
   `msedge.exe --headless --print-to-pdf` for the same HTML→PDF-attachment need**, with finer
   control over margins/format than the command-line flag interface, at the cost of the new
   emoji-glyph gotcha above (not confirmed either way whether `msedge.exe`'s CLI path has the
   same font-fallback gap — treat both as suspect for emoji/symbol glyphs until verified).
4. **This round used `needs input` instead of `blocked` for the resting status**, differing
   from the first round's choice, because by this round the owner was actively re-engaged and had
   asked a direct question needing his own decision (whether legal counsel is required) in
   addition to the two upstream task blockers — `needs input` surfaces that better than `blocked`
   when a named human decision is the live gate, not just an inert external dependency. Both
   choices are defensible depending on which condition is most salient at PUT time; re-check the
   comment thread's most recent human message before picking between them rather than always
   defaulting to whichever this task used last.
