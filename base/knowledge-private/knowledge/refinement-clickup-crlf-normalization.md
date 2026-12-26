---
title: ClickUp PUT description silently CRLF-normalizes on round-trip
source: discovery during refinement of task 869cpkj58 (Trip Planner — Accommodation Management CRUD)
type: discovery
date_integrated: 2026-04-28
tags: [clickup, refinement, char-budget, line-endings, api]
relevance_to_jengo: Refinement skill's 1500-2500 char target cannot be hit at exactly 2500 — ClickUp inflates description length by N (≈ line count) on the round-trip read.
---

# ClickUp PUT Description CRLF Normalization

## Core Claims
1. ClickUp's `PUT /api/v2/task/{id}` with `{"description": "..."}` accepts `\n` line endings but stores `\r\n` internally.
2. The next `GET` returns the description with `\r\n`, inflating Python `len()` by exactly the line count (one extra `\r` per `\n`).
3. The PUT itself returns HTTP 200 regardless of whether the body lands at the exact source length.
4. The refinement skill's 1500–2500 character target is measured on the source markdown, not the round-trip GET.

## Mechanism
- Source markdown written by Claude (`Write` tool) on Windows: pure `\n`, no `\r`. File-size bytes match Python `len()` for ASCII; multi-byte UTF-8 (em-dash `—`, `≥`, `×`) inflate bytes but not character count.
- JSON-encoded via Node, posted via curl `--data-binary @file`.
- ClickUp normalizes line endings to `\r\n` server-side (Windows convention) before persisting.
- Round-trip GET returns description with `\r\n`. A 2500-char source with 14 newlines becomes a 2514-char round-trip.

## Observed (869cpkj58)
- Source: 2500 chars, 16 newlines, 2515 bytes (em-dashes + ≥ + × inflate to UTF-8 multibyte).
- After PUT + GET: `len(description) = 2514` (= 2500 source + 14 added `\r`, since 14 of the 16 newlines fall inside the description body and ClickUp's normalizer touched them; 2 trailing newlines may have been stripped — exact accounting not pinned down).
- Spec target 2500 was technically met at write time but exceeded as observed via API after normalization.

## Implications for Jengo
**Refinement skill (`clickup-refinement.md`) char-budget rule must change:** target source markdown ≤ 2485 characters, not ≤ 2500. This guarantees the round-trip GET still satisfies 1500–2500 even after CRLF inflation, regardless of line count up to ~15.

For tighter safety on heavily-bulleted refinements (20+ lines): target ≤ 2475.

The 1500 lower bound is not affected — CRLF normalization only inflates, never shrinks.

## Connections to Existing Knowledge
- `knowledge/powershell-convertto-json-string-wrap.md` — different PUT-payload corruption mode (PowerShell JSON-build wraps strings)
- `knowledge/refinement-put-replaces-original-description.md` — same surface (PUT description), different concern (destructive replacement)
- `knowledge/write-tool-tmp-vs-bash-tmp-divergence.md` — Windows path/encoding gotchas around `/c/tmp/`

## Actionable Takeaways
1. Update `clickup-refinement.md` char target: 1500–2485 (was 1500–2500).
2. Add a new pitfall #11 to the skill describing CRLF normalization.
3. After PUT, do not assert `len(description) == source_len` — assert `len(description) <= source_len + line_count`.
4. When re-reading post-PUT to verify body landed (per pitfall #7), strip `\r` before comparing to source markdown.

## Knowledge Graph Additions
- Node: `clickup-crlf-normalization` (type: api-quirk)
- Edge: `clickup-crlf-normalization` → `clickup-refinement-skill` (constrains)
- Edge: `clickup-crlf-normalization` → `refinement-put-replaces-original-description` (sibling pitfall)
