---
title: Board-23 "aanvullend onderzoek" tasks are directly actionable via web research, unlike archief-insertion tasks
source: JengoWork board 23, task 1032, 2026-08-31
type: pattern
date_integrated: 2026-08-31
tags: [jengowork, board-23, a client, research-verification, refinement]
relevance_to_jengo: distinguishes a fourth board-23 task class from the three already-documented
  failure modes, and demonstrates a reusable technique for verifying a client-provided literature
  citation against an independent source
---

# Board-23 "aanvullend onderzoek" tasks are directly actionable, unlike archief-insertion tasks

## Core Claims

1. Board 23 ("Personal wishes of the client owner") has at least FOUR distinct task classes, not
   three. The three previously documented (see `[[a client-board23-galuchat-cabinet-923-924-needs-input-external-doc]]`)
   are: (a) archief/expertiserapport insertion (923/924/946 — text already drafted, blocked because
   the target document is inaccessible), (b) already-shipped feature claimed as new (1031), (c)
   claimed-upload-with-no-trace (1036/1037). A task phrased as "aanvullend onderzoek naar het
   dossier" (additional research into the dossier) — task 1032 — is a DIFFERENT class: it asks
   Jengo to actually produce new research (attribution, materials, provenance, literature), not to
   relay already-written text into a blocked destination.
2. This class is directly actionable with WebSearch/WebFetch during the SAME refinement session —
   no separate TODO dispatch needed — because the deliverable is the research itself, not a code
   change, and the board's own convention (README.md) is "Output (rapporten, antwoorden) in deze
   map opslaan en/of als comment op de taak" (save output to this folder and/or as a task comment).
3. A client-provided literature citation (magazine name + issue + date + page range) should be
   independently verified against an authoritative secondary source (an auction house lot page
   citing the same literature) before being treated as correct — auction catalogs for high-value
   Art Deco pieces routinely include a full bibliography with exact citations, and cross-checking
   against one is often the only citation-verification signal actually reachable through web search
   for a print-only 1980s French magazine article.
4. WebSearch's own auto-generated prose SUMMARY of results is not itself a verified source and can
   silently mis-state details present nowhere in the underlying pages (in this session, it initially
   asserted the article was "Vogue Décoration, 1987, issue 4, page 99" as if confirmed — that
   specific claim happened to be correct once WebFetch pulled the actual Sotheby's lot page text,
   but the summary text does not distinguish "read from the page" vs "the search model's own
   inference," so treating the WebSearch summary itself as ground truth would have been unsafe).
   Always WebFetch the actual source page(s) and quote from that fetched text before stating a
   specific fact as verified.

## Key Relations

- Task class (a) archief-insertion → blocked on external document access → resting state `needs
  input`, same open question every time.
- Task class (d) open research → Jengo performs the research directly → resting state depends on
  whether a genuine open question remains that only the client owner can resolve
  (e.g. a citation discrepancy, or a physical-object comparison Jengo cannot perform) → `needs
  input` if so, otherwise the research stands as a complete answer.
- WebSearch summary text ⊄ verified fact. WebFetch of the actual cited page = verified fact (still
  scoped to what that one secondary source claims, not primary-source-certain).

## Implications for Jengo

On any future board-23 (or similar single-client research board) task phrased as "aanvullend
onderzoek" / "verder onderzoek" / "diepgaander onderzoek" rather than "voeg toe aan [document]":
attempt the research directly in the same session using WebSearch + WebFetch, scoped exactly to
what the task restricts (in 1032's case: "geen uitbreiding naar andere ontwerpers" — stay within
Groult/Chanaux). Save findings to `a client-wensen/<taskId>-*.md`, post a plain-language comment,
and only fall back to `needs input` for a genuine remaining gap (a citation that can't be resolved
from Jengo's side, a physical comparison only the human expert can make) — not as a default because
the topic is research-shaped.

## Connections to Existing Knowledge

- `[[a client-board23-galuchat-cabinet-923-924-needs-input-external-doc]]` — the three prior board-23
  failure modes this task class sits alongside as a fourth, distinct (successful, not a failure
  mode) class.
- `jengo-knowledge-private/knowledge/a client-board23-content-request-inaccessible-target-document-923.md`
  — same board, contrasting task class.

## Actionable Takeaways

- Don't default a research-shaped board-23 task straight to `needs input` because a prior sibling
  cluster on the same object (923/924/946) rested there — check what's actually being asked first.
- When a task cites a specific literature reference, actively try to verify it (don't just relay it
  back unverified) — a mismatch found this way is itself a useful finding to hand back to the
  domain expert, not a failure of the research.
