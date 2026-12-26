---
title: Refinement budget burn when ticket spec includes explicit file-structure layout
source: Session refining 869cpkj6h ([SHOULD] WordPress Plugin with Auto-Login, Trip Planner)
type: pattern
date_integrated: 2026-04-28
tags: [clickup, refinement, budget, file-layout, agent-cycles]
relevance_to_jengo: Cuts trim-iteration cost on backlog refinements that ship with predefined directory trees
---

# Refinement budget burn when ticket spec includes explicit file-structure layout

## Core Claims
1. Backlog tickets that include an explicit `Plugin Structure` / directory tree with 6+ files trigger an instinctive paragraph-form enumeration in the refined Frontend Requirements section.
2. Paragraph form blows the 2485-char source budget every time. Compact form (semicolon-separated `name (role); name (role); ...`) fits.
3. The trim cycle is observable as repeated 100-char-at-a-time edits — a signature of starting from the wrong shape, not from oversize content.

## Key Concepts
- **Ticket layout sections:** ASCII trees, bullet lists of paths, "Files to create" — any structured enumeration the implementer must touch.
- **Compact-form:** semicolon-joined `path (one-clause role); path (one-clause role); ...` running as a single sentence.
- **Trim cycle:** sequential edits that each shave 50–150 chars. More than 3 cycles for one task = signal the initial shape was wrong.

## Architecture / Mechanism
The 1500–2485 source-char budget (per `clickup-refinement.md` pitfall #12) is fixed. An average plugin/feature ticket needs:
- 1 lead-context paragraph (~300 chars)
- 1 Backend Requirements paragraph (~250 chars)
- 1 Testing Requirements paragraph (~350 chars)
- 1 Acceptance Criteria block of 6–8 items (~450 chars)
- = ~1350 chars committed before Frontend Requirements

That leaves ~1100 chars for Frontend. With 6 files at ~100 chars each in paragraph form = 600 chars for the file list alone, plus build-script + config-change paragraphs = 800–900 chars. Already at the edge. Add a top-level layout sentence and any preamble and you overflow.

Compact form fits the same 6 files in ~500 chars.

## Implications for Jengo
- When the ticket body shows a directory tree or numbered file list, draft compact form FIRST. Don't write the long version first and trim down.
- Reserve narrative form for sections without enumerations (lead context, backend rationale, testing strategy).
- 11 trim cycles for one task (this session: 3365→2470) ≈ 10 wasted minutes of model time. Multiplied across a 56-task backlog = real cost.

## Connections to Existing Knowledge
- `clickup-refinement.md` pitfall #12 — the 2485 budget itself
- `clickup-refinement.md` pitfall #8 — "PUT replaces original" — implies preserving the original enumerations, which is exactly when this pattern triggers
- `feedback_namespace_tmp_files.md` — different concern (parallel-session collisions), but same `/c/tmp/${TASK_ID}_*` naming convention used here

## Actionable Takeaways
- Before drafting Frontend Requirements, count files in the ticket's structure section. If ≥6, commit to compact form upfront.
- Pattern: `Files: path1.ext (role); path2.ext (role); path3.ext (role); ...` — one sentence, not bullets.
- Build scripts and config changes can stay sentence-form because they're each one logical unit, not enumerations.
- Treat 3+ trim cycles as a signal to rewrite the section in compact form rather than continuing to shave words.
