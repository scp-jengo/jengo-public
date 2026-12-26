---
title: Self-disclosed spec deviation claims equivalence but only covers part of a multi-part Done-when
source: JengoWork task 386 (coachingplatform, PR #9)
type: pattern
date_integrated: 2026-08-16
tags: [code-review, coachingplatform, acceptance-criteria, deviation-claim, done-when-checklist]
relevance_to_jengo: adds a named check to the review protocol's growing family of "claim to verify, not fact to inherit" findings — this variant is about an IMPLEMENTER'S OWN disclosed design deviation, not a reviewer's inherited prior verdict.
---

# Self-disclosed deviation claims equivalence but only covers part of a multi-part Done-when

## Core Claims

1. When an implementer's own "done" comment explicitly discloses a deliberate substitution
   ("chose X instead of Y: same effect, simpler"), that claim of equivalence is exactly as
   much a claim to verify as any inherited prior review verdict — being self-disclosed and
   honestly framed does not make it correct.
2. A task's Done-when line is frequently a conjunction of several independent, separately
   checkable clauses ("upload X, organize into Y, delete via Z"). A substitution can
   genuinely satisfy some clauses while silently dropping another, and "same effect" reads
   as true for the clauses it actually preserves.
3. This is easy to miss because the deviation is disclosed in good faith, not hidden — a
   reviewer who reads the comment as candor rather than as a claim can rubber-stamp the
   dropped clause along with the honestly-delivered ones.

## Key Concepts

- **Multi-part Done-when** — an acceptance line like "tenant kan bestanden uploaden, in
  folders organiseren en verwijderen via beheer" (upload, organize into folders, delete) is
  three separate, independently falsifiable requirements, not one fuzzy goal.
- **Disclosed substitution** — an implementer choosing DB storage over a file/folder
  hierarchy and saying so plainly ("Gekozen voor DB-opslag in plaats van bestandsmap: zelfde
  effect") is honest, but "zelfde effect" is itself the unverified claim.

## Architecture / Mechanism

Task 386 (Kennisbank: document store per tenant met folderstructuur) asked for a per-tenant
document store organized into named folders (bijv. diensten/, achtergrond/, materiaal/),
uploadable (pdf/docx/md/txt) and deletable via beheer. The shipped implementation
(`backend/Coach.Api/Models/Kennisbank.cs`, `KennisbankEndpoints.cs`,
`frontend/src/pages/Kennisbank.tsx`, commit `e5300f1c` in PR #9) built a per-tenant
`KennisDocument` DB table instead of a file/folder tree. Checking each Done-when clause
independently:
- Upload pdf/docx/md/txt → ✅ correct (`KennisChunker.PdfNaarTekst`/`DocxNaarTekst`, 15MB cap)
- Delete via beheer → ✅ correct (`DELETE /api/kennisbank/{id}` + a ✕ button in the UI)
- Organize into folders → ❌ missing entirely. `KennisDocument.Bron` (Kennisbank.cs:17) is a
  fixed, SYSTEM-set enum (`intake | website | upload | profiel`) — the tenant cannot create a
  folder, rename one, or move a document between them. The beheer UI (`Kennisbank.tsx:259`)
  just renders that badge on a flat, ungrouped list.

## Implications for Jengo

Add this as its own check in the review checklist family (alongside the many
"X is a claim to verify, not a fact to inherit" checks already documented for reviewing PRs,
merges, and inherited verdicts): **whenever a task's own comment discloses a deliberate
substitution and claims it's equivalent, split the task's Done-when into its individual
clauses and verify EACH one against the substitution independently** — don't accept
"same effect" as covering every clause just because it covers the clauses actually checked.

## Connections to Existing Knowledge

- [[coachingplatform-single-shared-pr-bundles-many-jengowork-tasks]] — same repo/PR pattern
  (board 8 ships one giant PR; isolate and verify per-task without touching the shared PR).
- Sibling to the review protocol's `PATTERN-CONSISTENCY-VS-EXPLICIT-NEW-AC` and
  `BULLET-TAG-VS-FULL-SPEC` checks (jengo-agi AgentCoordinator review prompt) — those catch a
  diff that LOOKS complete because it matches a sibling pattern or a tagged commit; this one
  catches a diff that looks complete because the implementer's own honest deviation note
  reads as covering more than it actually does.

## Actionable Takeaways

- On any review where the task/PR comment says "chose A instead of B, same effect": enumerate
  the Done-when's individual clauses first, then check the substitution against each one by
  name, not against the Done-when as a single fuzzy goal.
