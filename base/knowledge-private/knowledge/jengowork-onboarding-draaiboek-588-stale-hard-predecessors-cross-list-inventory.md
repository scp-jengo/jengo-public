---
title: "Task 588 onboarding-draaiboek: 'hard predecessors' were pre-migration IDs already superseded by shipped work scattered across 5 different JengoWork lists"
source: JengoWork task 588 (Jengo AGI board, TODO dispatch, 2026-09-30)
type: pattern
date_integrated: 2026-09-30
tags: [jengowork, hard-predecessor, cross-list-inventory, human-override, pdf-deliverable, onboarding]
relevance_to_jengo: reusable technique for any "onboarding/runbook" or "audit current state" ticket whose own Technical notes cite a stale hard-predecessor ID
---

# Task 588: stale hard-predecessor citation + cross-list inventory as the actual unblock

## Core Claims

1. **A task's own "HARD PREDECESSORS" citation can be a pre-migration ClickUp ID with no live JengoWork counterpart at all** — not just stale-status (still open) but literally unfindable by ID or keyword search anywhere in the list it lives on. Task 588's Technical notes named `869efuk6t` and `869efw35z` as blocking; neither existed as a fetchable JengoWork task (`GET /api/v2/task/<hexid>` returned the SPA HTML fallback, not JSON), and neither turned up via a 441-task keyword sweep of the list's own `name`+`description` fields.

2. **The right response to a stale predecessor citation is NOT to assume it's resolved, and NOT to block on an unfindable ID — it's to independently re-derive whether the underlying CONCERN (not the ticket) has been addressed**, by searching the wider space (all boards/folders, not just the current list) for the real capability. `GET /api/v2/space/<id>/folder` enumerates every list across every folder in one call — the current task's own list (Jengo AGI, list 1) is rarely where a cross-cutting product concern (customer SSO, workspace provisioning, billing) actually lives; those live in their OWN dedicated lists (`Jengo Cloud Workspace` list 31, `Identity and Access Management System` list 44, `Jengo Commerce` list 68).

3. **A human's own most recent comment can narrow the effective ask far below the ticket's original Done-when list, and that comment wins.** Task 588's Done-when demanded 2 hard-predecessor resolutions + a live 2x-repeated <30min test; the owner's actual last comment was "I think a lot of it is implemented already but maybe you can make a pdf and attach it to this task" — a much smaller, achievable, low-risk ask. Doing exactly that (and being explicit in the follow-up comment about what the full original Done-when still needs) respects both: the human gets what they asked for now, and the record stays honest about what's still open.

4. **The "hard predecessor" concern was, in substance, already resolved — just never linked back to task 588 or its cited IDs.** Cross-list evidence: workspace/onboarding portal (task 1157, done), tenant registry + admin UI (1472/1475, done), demo-client E2E from nothing to a working session (3467, done), IAM social+enterprise SSO with auto-create-on-first-login (1768, done), commerce plan/checkout/Stripe (3689-3697, mostly done, a few pieces still `acceptance`), a client draft-invoice generation (590, done). This is the same shape as `predecessor-merged-but-scope-already-shipped-by-unlinked-followup-869er68p5.md` and `phased-roadmap-comment-merged-phases-never-linked-back-to-clickup.md`, but the NEW wrinkle here is that the predecessor was never even a real, resolvable-by-ID ticket in the first place — the whole concern had migrated to an entirely different naming scheme (F-numbered roadmap items plus ad-hoc product-epic tasks) with zero cross-reference.

## Key Concepts

- **Cross-list inventory via the folder tree beats a same-list keyword sweep** when a ticket's blocking concern is architecturally cross-cutting (auth, billing, provisioning) rather than same-domain. `space/<id>/folder` → pick the folder whose name matches the concern's product area → `list/<id>/task` on each candidate list.
- **A found "done" task under a completely different name/ID is stronger evidence than an unresolved predecessor citation is counter-evidence** — trust the live, verifiable done work over a stale citation that can no longer even be fetched.
- **When full DoD completion is genuinely blocked (a real live timed test not run) but a narrower, real, human-requested deliverable IS achievable, ship the narrower deliverable and route to `needs input`** — don't silently claim full completion, and don't block outright when real, valuable, literally-requested work is possible right now.

## Architecture / Mechanism

PDF generation for a business-facing deliverable: ReportLab's `Paragraph`/XML markup does **not** support most named HTML entities (`&mdash;`, `&ndash;`, `&rarr;`, `&lsquo;`, `&rsquo;`, `&bull;`, `&aacute;`, etc.) — only the XML built-ins (`&amp;` `&lt;` `&gt;` `&apos;` `&quot;`) plus numeric refs (`&#8212;`). Using the unsupported ones renders literal text (`&bull;`) or a fallback glyph box, invisible until you actually extract the generated PDF's text with `pypdf` and read it back — a build that "succeeds" with exit code 0 says nothing about this. Fix: write actual Unicode characters directly in the UTF-8-saved Python source (`—`, `–`, `'`, `'`) instead of entities, and for characters outside WinAnsi/cp1252 (e.g. `→` U+2192), use plain ASCII (`->`) instead of hoping the base-14 Helvetica font covers it. `ListFlowable(bulletType="bullet")` already draws its own bullet glyph — do not also prepend `&bull;`/`•` text to each item.

## Implications for Jengo

- On any "onboarding/runbook/draaiboek" or "current-state audit" ticket, before touching the Done-when's harder acceptance criteria, check whether the human's own most recent comment already redefined the achievable scope for *this* session — implement that first, explicitly, then state in the same comment what the original Done-when still needs.
- Before citing a task ID as evidence a predecessor is unresolved, actually try to `GET` it. A predecessor ID that 404s/HTML-falls-back is a signal to broaden the search across the WHOLE space's folder tree, not a signal to block.
- Building any ReportLab PDF: `pypdf`-extract and eyeball the text of every generated page before attaching it anywhere — a "successful" build can still ship literal `&bull;`/mojibake glyphs to a human reader.

## Connections to Existing Knowledge

- [[predecessor-merged-but-scope-already-shipped-by-unlinked-followup-869er68p5]] — same "concern resolved under an unlinked ID" shape, single-repo; this doc is the cross-*list* (not cross-repo) variant with a fully unfindable predecessor ID.
- [[phased-roadmap-comment-merged-phases-never-linked-back-to-clickup]] — same "shipped work never linked back to the ticket that named it" root cause.
- [[obsolete-migrated-task-named-successor-verify-forward-not-reopen-447]] — same migration-drift family: an old ID's meaning has moved on, verify forward instead of trusting the old citation.

## Actionable Takeaways

- Added a concrete example of the space/folder-tree cross-list search technique (`GET /api/v2/space/<id>/folder` then targeted `list/<id>/task` sweeps) for future "where does concern X actually live" investigations on JengoWork.
- Recorded the ReportLab named-entity gotcha so a future PDF-deliverable task doesn't ship the same literal-`&bull;`/glyph-box defect.
