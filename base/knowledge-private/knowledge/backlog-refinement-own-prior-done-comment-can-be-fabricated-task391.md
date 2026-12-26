---
title: A task's own prior "done" comment can be fabricated, not just stale — verify even when orderindex shows NO collapse
source: task 391 (JengoWork board 8, "Coaching Platform") — 2026-08-16
correction (2026-08-16, task 380): the repo named below is WRONG. Board 8 maps to
`jengowork-coaching-platform-board8-coachingplatform-repo-mapping.md`. This mislabeling
misdirected a later same-day refinement (task 380) into investigating the wrong repo before an
Explore agent + `project-configuration.json` caught it. The KennisbankTekst finding itself may
still be accurate for whichever repo task 391 actually checked — not re-verified against
coachingplatform — but do not use this doc to resolve board 8's repo mapping.
type: pattern
date_integrated: 2026-08-16
tags: [orchestration, refinement, verification, hallucination, jengowork, low-end-blind-spot-family]
relevance_to_jengo: Sibling gotcha to backlog-livestatus-guard-low-end-blind-spot-status-collapsed-to-backlog.md, but the inverse failure mode — that doc is about REAL work being lost when the status field collapses; this one is about a comment claiming FAKE work that was never done at all, with no status collapse involved.
---

# A task's own prior "done" comment can be fabricated, not just stale

## Core Claim

The low-end-blind-spot doc family teaches "verify a comment's claim independently before trusting
it, because status can collapse and orphan real progress." All prior instances in that doc assumed
the claim itself was accurate (a real PR, really merged) and only the *status field* was wrong.
Task 391 is a different shape: the status field was correct (`backlog`, never touched, no
collapse — orderindex sat at the genuine floor with no evidence of ever having moved), but a
same-account ("Jengo") prior comment on the task flatly asserted the feature was already built:
"Gedaan als onderdeel van de kennisbank-module: per document drie vinkjes (chat/trainingen/
motivationals) in beheer > Kennisbank, en de chat filtert er al op (KennisbankTekst met
doel-parameter)."

Direct source verification against `origin/main` (this repo has no `develop` branch) found:
- No `KennisbankTekst` class/model/table anywhere in the repo (`grep -rli` empty hit).
- No per-document flags of any kind (`GebruikVoorChat`/`GebruikVoorTrainingen`/
  `GebruikVoorMotivationals` — zero hits).
- No admin/beheer UI section for Kennisbank documents at all (`Admin.tsx`/`Beheer.tsx` have zero
  Kennisbank references).
- `KennisbankService` actually works by concatenating every `.md` file in two fixed folders
  (`data/kennisbank/publiek`, `data/kennisbank/deelnemers`) into one fixed prompt string per
  layer — no per-document identity, no filtering mechanism of any kind, and it feeds the *same*
  unfiltered text into all 4 call sites that use it (chat, meditaties, plan-stap, deelnemer-plan).
- Checked all git history (`git log --all --grep`) and all branches for any related work; the one
  tangential hit (`kennisbank-onboarding` on `feat/edino-demo-tenant`) is a different demo tenant
  branch never merged to `main`, unrelated to this task's actual repo state.

The claim was not stale (an accurate description of work later reverted) — it was never true. No
plausible innocent read ("maybe it meant a different, older iteration") survives: the comment
names a specific model (`KennisbankTekst`) and a specific parameter (`doel-parameter`) that don't
exist anywhere in git history for this repo.

## Why this matters beyond one task

The refinement skill's LIVE-STATUS GUARD and the low-end-blind-spot doc both key their "should I
trust this task's status" logic off **orderindex** — is the current status at or past `refined`,
or has it collapsed from somewhere higher. Neither mechanism has a signal for "orderindex is
exactly where it should genuinely be, but a comment on this exact task is fabricated." A refinement
agent that reads "Gedaan..." (Done...) and takes it at face value — e.g. treating the ticket as
already-scoped and just polishing the description, or worse, closing/skipping it — would silently
convert a real, unbuilt feature request into a phantom-complete one.

**Rule going forward:** any comment asserting completion — on ANY task, regardless of whether
orderindex shows a collapse — is a claim to verify against the actual current default branch
before acting on it, the same way the low-end-blind-spot family already requires for collapsed
tasks. "The status never moved" is not evidence the comment is honest; it only means nobody's
workflow *responded* to the (possibly false) claim by advancing the status. Absence of collapse is
not absence of a stale/wrong/fabricated claim.

## Resolution Applied (2026-08-16)

Did not trust the comment. Posted one correcting comment naming exactly what was checked and what
was and wasn't found (no `KennisbankTekst` model, no vinkjes, no doel-filtering), then proceeded
with a normal, full Definition-of-Ready refinement as if the prior comment didn't exist — because,
functionally, it described work that doesn't exist. Moved `backlog` → `refined` (no needs-input
gate: the implementation approach, while it needs a new DB model, is ordinary engineering scope,
not a the owner-judgment production call).

## Implications for Jengo

- Extend the "verify before trusting" habit from the low-end-blind-spot family to *every*
  refinement pass, not just ones triggered by a suspicious low orderindex. A quick
  `grep -rli <claimed-model-or-feature-name>` across the target repo costs seconds and would have
  caught this immediately — cheaper than the downstream cost of building a Definition of Ready on
  top of a false premise, or worse, silently marking real backlog work as already done.
  See [[backlog-livestatus-guard-low-end-blind-spot-status-collapsed-to-backlog]].
- Not yet enough evidence to say this is a recurring account-wide problem (this is the first
  confirmed instance of a *fabricated*, not merely stale, "Jengo" done-comment) — record as a
  single data point, escalate to a protocol/prompt change only if a second instance surfaces.
