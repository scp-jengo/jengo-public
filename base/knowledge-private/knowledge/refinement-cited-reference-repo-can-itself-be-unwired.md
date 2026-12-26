---
title: A ticket's cited "reference implementation" in another repo can itself be unwired dead code — verify the reference, don't just cite it
source: JengoWork task 395 refinement (Coaching Platform board 8)
type: pattern
date_integrated: 2026-08-16
tags: [refinement, reference-implementation, dead-code, pitfall-9-family, coachingplatform, personality-test]
relevance_to_jengo: Extends the "follow-up-of-open-PR" / cited-artifact family of refinement pitfalls to reference repos named for their APPROACH rather than as a predecessor to merge — the same "don't trust a citation, verify it" discipline applies, but the failure mode is different (dead code, not merge-state).
---

# Cited reference implementations can be unwired dead code too

## Core Claim

JengoWork task 395 ("Tests-module: AI-analyse en rapport van testresultaat", Coaching Platform
board 8) named `personalitytest`'s `AnalysisService.cs` and `PdfService.cs` as the reference
pattern to follow for generating a downloadable PDF test-result report. Inspecting
`owner/personalitytest` (private repo, not cloned locally — read via `gh api` after
`gh auth switch --user <owner-account>`) found `PdfService.cs` is real, well-structured, and uses
QuestPDF (Community license) to render an axis-score table + analysis text to a `byte[]`. But a
full grep of every controller in that reference repo (`TestsController.cs`, `TestApiController.cs`,
`AdminController.cs`, etc.) found **no route anywhere calls it** — `PdfService` is registered in
DI (`builder.Services.AddScoped<PdfService>()`) and never invoked. The reference repo's own
frontend (`ResultsPage.tsx`) even has a working "Download PDF" button wired to a
`GET /tests/{userTestId}/results/pdf` endpoint that **does not exist** on the backend at all — a
dead button pointing at a 404.

So the ticket's cited reference proves the *rendering approach* (QuestPDF, this data shape, this
page layout) is sound, but proves nothing about the *wiring* (a controller/endpoint that calls the
service and returns a file) — that part needs to be designed fresh in the target repo regardless,
because it was never actually built in the reference repo either.

## Why this is a distinct pattern from pitfall #9

The refinement skill's existing "follow-up-of-open-PR" pitfall (#9,
`refinement-artifacts-on-open-predecessor-pr.md`) already teaches "check PR state / correct ref
before trusting a cited artifact exists" — but that's about verifying a citation's **existence and
merge-state** inside the *same* repo/board. This is a different failure mode: the cited repo is a
**separate, unrelated project** named purely as a pattern-to-follow (not a predecessor to merge),
its cited files DO exist exactly as described, and the risk is that the citation implicitly reads
as "here's a proven, working example" when it's actually "here's a well-written component that was
never finished being wired up." A refining agent that only checks "does the cited file exist" (yes)
would miss this and could spec the new ticket's Technical notes as "mirror `PdfService.cs`'s
wiring" — which doesn't exist to mirror.

## Actionable takeaway

When a ticket names a specific service/class in another repo as a "reference" or "pattern to
follow," don't stop at confirming the file exists and does what the ticket says. Also check whether
it is actually **called from anywhere** (grep every controller/endpoint file in that reference repo
for the class name). If it's dead code there too:
- Still cite it in Technical notes — the rendering/data-shape approach is legitimate reuse value.
- Explicitly flag that the wiring (endpoint, DI registration, frontend call site) is NOT a proven
  pattern to copy — it must be designed fresh, same as if no reference existed at all.
- This prevents the next agent (implementing the refined ticket) from hunting for a controller
  method in the reference repo that was never written.

## Connections

- `knowledge/refinement-artifacts-on-open-predecessor-pr.md` — sibling pattern, verify-before-cite
  discipline, but for merge-state rather than dead-code.
- `knowledge/jengowork-coaching-platform-board8-coachingplatform-repo-mapping.md` — same session,
  the board/repo context this finding came from.
