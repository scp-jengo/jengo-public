---
title: Refinement ticket cites a spec document that never existed in the repo
source: JengoWork task 3520 (simple-translation-manager, board 47), 2026-09-16
type: pattern
date_integrated: 2026-09-16
tags: [clickup-refinement, phase-2, source-verification, jengowork]
relevance_to_jengo: refinement sessions trust a ticket's own citations by default; this generalizes the existing "ticket cites the wrong code path" pitfall to citations of design/spec DOCUMENTS, which fail silently in a different way (no file to misread — it's simply absent).
---

# Refinement ticket cites a spec document that never existed in the repo

## Core Claims
1. A backlog ticket cited "Zie PROPOSAL.md sectie 11" as the source of its design detail (source_hash, stale-flag, machine/reviewed/approved status model).
2. `PROPOSAL.md` does not exist anywhere in the `simple-translation-manager` working tree, and `git log --all --full-history -- "*PROPOSAL*"` returns zero hits — the file was never committed, in this repo, ever.
3. The ticket's own prose was still detailed enough to write a full, unambiguous spec without the missing document — the citation was a dangling pointer, not a load-bearing dependency.
4. The ticket also assumed prior state that doesn't exist: it described `clean-stale-translations` as an existing "manual herstelactie" (manual repair action) that detection would replace, and referenced `wp stm find-stale` as an existing dashboard/CLI check. Neither command exists in the codebase (`includes/class-cli.php` registers only `import_posts`, `find_missing`, `stats`). Both are entirely new work, not existing-but-different behavior.

## Key Concepts
- **Dangling doc citation**: a ticket's own text can reference an external design artifact (a PROPOSAL.md, an ADR, a Notion doc) that was planned, discussed, or written for a DIFFERENT session/repo/tool and never actually landed in the repo the ticket names. Unlike a stale code citation (the file existed once, or exists but changed), a dangling doc citation often means the file never existed at all in this repo's history.
- **Assumed-existing feature**: a ticket can also describe the CURRENT state of a system inaccurately — narrating an existing command/behavior that would need to be extended, when in fact no such command exists yet. This compounds with a missing spec doc: without PROPOSAL.md to check the ticket's factual claims against, an agent has to verify every claim against the live codebase directly.

## Key Relations
- A missing spec document does NOT block refinement by itself — it's a citation error, not an open design question. Contrast with `refinement-decision-proposal-not-bare-diagnosis-1573.md`, where genuine ambiguity blocks and needs the owner's call. Here the ticket's own description carried enough functional intent to draft Problem/Solution/Done-when without the cited doc.
- This generalizes `refinement-ticket-technical-notes-can-cite-wrong-code-path-3142.md` (a ticket's OWN pre-written Technical notes citing dead/wrong code) to the document layer: a citation can be wrong about a FILE'S EXISTENCE, not just its content.

## Architecture / Mechanism
Verification method used: `Glob **/PROPOSAL.md` (zero matches in working tree) + `git log --all --full-history -- "*PROPOSAL*"` (zero matches across all history, all branches). This two-step check — working tree AND full git history — is cheap (well under a minute) and conclusively rules out "the file was deleted at some point" as well as "the file was never checked in."

## Implications for Jengo
- During refinement Phase 2 (codebase analysis), when a ticket cites a specific file/doc as its design source, verify the file EXISTS (`Glob`) before trying to read its content — don't assume a cited path is real just because the rest of the ticket reads as well-informed.
- If the cited doc is missing: don't stall or bounce to `needs input` on that basis alone. Check whether the ticket's own prose is self-sufficient to write Problem/Solution/Done-when. If yes, proceed to `refined`, note the missing citation as one Technical notes sentence (so a future reader doesn't waste time re-searching for it), and lower `intent_confidence` slightly to reflect the reduced ability to cross-check the ticket's more detailed/nuanced claims (in this case 80% → 65%, since some design nuances — exact status transition rules, whether a hash column should be renamed vs. duplicated — genuinely can't be confirmed without the missing source).
- Also verify any "existing feature X needs to be extended/replaced" claim the ticket makes against the live code (WP-CLI command registrations, class method names) — a missing spec doc raises the odds the ticket's narration of current state is itself imprecise, since whoever wrote it may have been working from the same missing document's assumptions rather than the live repo.

## Connections to Existing Knowledge
- `refinement-ticket-technical-notes-can-cite-wrong-code-path-3142.md` — sibling pattern, code citation instead of doc citation
- `refinement-architectural-reframe-when-spec-mismatches-codebase.md` — the "one plain Technical notes sentence" convention used here for the missing-doc note
- `jengowork-lango-board64-preseeded-backlog-verify-trim-advance-3150.md` — task 3520 also arrived bulk-seeded with non-null value/effort/intent_confidence while still `backlog` with zero comments, same pre-seeding pattern, different board (Translation Manager, board 47) — confirms the pattern isn't specific to Lango/board 64.

## Actionable Takeaways
- Added a Phase 2 pitfall note to `clickup-refinement.md` naming this check explicitly (Glob + full-history git log on any cited spec/design document before trusting it).

## Update (2026-09-16, task 3519): third confirmed instance, same board, same missing proposal

Task 3519 (JS adapters: vanilla jengo-i18n.js + i18next-preset) cited the identical missing
`jengo-knowledge-private/proposals/2026-09-i18n-standard/PROPOSAL.md sectie 5` — same file, same
initiative, third sibling ticket on this cluster (after 3516 and 3520) to cite a document that
was never written to disk. Confirms the gap is a property of the whole cluster's source
material, not a one-off typo on a single ticket — any remaining cluster ticket (3515, 3517,
3518) can be assumed to cite the same dead path without re-checking.

**New this session — the sibling-cluster-reading technique paid off concretely.** Task 3515's
description alone gave the catalog format; reading the LIVE CODE of a named sibling ticket's
project (not just its ClickUp prose) gave something the missing proposal itself would have had
to specify anyway: `seo-god/frontend/src/i18n/index.ts` is a real, ~45-line, hand-rolled
i18next bootstrap (resource loading, `localStorage`-backed stored-language read/persist,
`fallbackLng: 'en'`) — and it's the concrete extraction source for the "10-line i18next preset"
half of 3519's spec, the same role a client-platform's `LanguageContext.jsx` played as the
extraction source for `jengo-components/react/i18n` (task 697). Don't assume a missing-proposal
ticket forces an abstract/hypothetical spec — grep the codebase for whatever concrete pattern
the ticket says already exists elsewhere ("gelijk aan wat seo-god en a client al doen") before
drafting Done-when from imagination.

**Distinguish two adjacent i18n packages in `jengo-components` — don't conflate them.**
`react/i18n/` (task 697, already shipped) is `LanguageProvider`/`LanguageSwitcher`: active-
language UI STATE, assumes the consumer already owns an i18next instance. The i18n-standard
cluster's `i18n/adapters/react-i18next-preset` (3519, not yet built) is one layer BELOW that —
the i18next `init()` bootstrap itself, wiring the catalog format 3515 will define. A ticket that
only glances at `COMPONENTS.md` could wrongly conclude the React side is already done; it isn't
— read the actual package boundary before concluding overlap.
