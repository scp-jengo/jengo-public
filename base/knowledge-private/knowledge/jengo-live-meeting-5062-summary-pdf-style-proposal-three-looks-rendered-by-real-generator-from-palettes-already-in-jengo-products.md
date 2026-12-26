---
title: jengo-live-meeting 5062 - when the house-style template is unreachable, answer with a proposal: three looks rendered by the real PDF generator, built from palettes already in Jengo products
source: JengoWork board 6 task 5062 (follow-up of 5049), backlog refinement session 2026-10-10
type: pattern
date_integrated: 2026-10-10
tags: [jengo-live-meeting, summary-pdf, house-style, theme, proposal, decision-proposal, e-drive, 5062, 5049]
relevance_to_jengo: any task blocked on a reference that lives on a machine the agent host cannot read (the E: drive) can often be moved forward with a proposal the human only has to pick from
---

# What happened

5062 asked the owner for the house-style template values (the folder on E: and the HNTKC8 reference PDF). Before this session
a human comment from the owner had already redirected it: "Maybe you can make a proposal for a style and attach an example
and a template as pdf to the task." So the refinement did the proposal itself instead of bouncing a bare question.

# The method (reusable)

1. **Get the real generator without touching a base repo.** The local clone of jengo-live-meeting was 24 commits behind and dirty.
   `git fetch origin` then `git archive origin/develop lib package.json public/favicon.svg | tar -x -C <scratch>` gives a runnable
   copy of `lib/summary-pdf.js` + `lib/pdf-writer.js` (zero npm deps) at the merged state (5049 PR #103, merge eb1868d, verified an
   ancestor of origin/develop).
2. **Candidates come from evidence, not invention.** Palettes already in Jengo products:
   jengo-web (the chat app) = near-black `#1A1A1A` with gold `#F5C518` (most used colour in its source),
   Jengo Meet's own icon = navy `#0F172A` + green dot `#16A34A` (public/favicon.svg, also the dominant colours of its CSS),
   and today's default in `DEFAULT_THEME` = `#071E07` + `#16A34A`. Options A (black/gold), B (navy/green, recommended because the PDF is
   made by Jengo Meet), C (keep today's). B and C look alike (only the band shade differs): say so in the proposal.
3. **Render each option through `loadTheme(theme.json)` + `buildSummaryPdf`**, i.e. the exact documented `SUMMARY_PDF_THEME` path, so the
   sample is the real output and the theme file shown in the proposal is the file that would ship.
4. **One combined PDF** (page 1 proposal + question, page 2 style sheet with diagram, role table and the theme JSON, pages 3-5 the three samples)
   attached with `POST /api/items/{id}/attachments`; re-GET the same URL lists it (size matched).

# Gotchas hit

- A theme logo must be a JPEG, which has no alpha: the rounded-corner app icon needs flattening onto each option's header colour
  (Pillow, per option), otherwise white corner pixels show on the dark band. PyMuPDF opens an SVG (`fitz.open(stream=svg, filetype='svg')`)
  so no extra converter is needed.
- reportlab `Frame.addFromList(list, canvas)` consumes the list: keep the leftover check (raise if anything is left) or overflow is silent.
  A Table wider than its frame spills right; keep colWidths <= frame width (a 336 pt table in a 320 pt frame).
- `fitz` `insert_pdf` + `page.insert_text` is enough to label the sample pages of the generated PDFs without regenerating them.
- Bash heredoc with an odd number of apostrophes in a Python script ended with `unexpected EOF` (again, see the existing memory note);
  write such scripts with the Write tool.
- Sample times render in the host timezone (14:05 for a 12:05Z start): fine for a proposal, but say so if a time is compared.

# JengoWork behaviour confirmed

- Order that worked: attach file, PUT name+description only (ASCII, 2246 chars, no mojibake on re-read), POST comment, PUT status `needs input`
  (accepted, no gate), then PUT value/effort/risk/intent_confidence separately: status stayed `needs input` (no auto-advance to refined).

# Left open for the owner

Pick A/B/C, or make the real template readable. Nothing was compared against the real template, so confidence in the spec is 60. If the
template wants a different page structure (cover page, section order, address footer) that is a layout change in `lib/summary-pdf.js`,
not a theme change.

Related: [[jengo-live-meeting-5049-summary-pdf-whatsapp-delivery-registry-plus-bridge-gate-signed-url-house-style-template-unreachable]].
