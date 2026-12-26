---
title: Refinement — verify a task's named vendor capability against the project's own design doc; split an unresolved fork into a sibling needs-input task
source: JengoWork task 3154 (Sinema, board 27), refinement session 2026-09-14
type: discovery
date_integrated: 2026-09-14
tags: [refinement, clickup-refinement, decision-proposal, sinema, vendor-capability, split-ticket]
relevance_to_jengo: prevents refining a spec around a product feature that does not exist, and generalizes the existing TODO-phase "split ticket" pattern to the backlog/refinement phase
---

# Refinement — verify a task's named vendor capability against the project's own design doc; split an unresolved fork into a sibling needs-input task

## Core Claims
1. A backlog task's literal text can name a specific external vendor/product capability that
   the project's own authoritative design doc explicitly says does not exist for that vendor —
   and this is discoverable cheaply (one grep) before writing a Definition of Ready around it.
2. A backlog task can arrive pre-seeded with non-null `value`/`effort`/`intent_confidence` and a
   detailed prior investigative comment, and still never have advanced past `backlog`, because
   the prior session correctly identified a real blocker (a missing predecessor) but the task's
   OWN scope also silently bundled a second, unrelated, unresolved fork (vendor choice) that
   nobody had surfaced yet.
3. When only PART of a task's scope is a genuine the owner-only decision fork, the better move is
   not "refine the whole thing" and not "send the whole thing to `needs input`" — it is to
   descope the resolvable part into `refined` (with a `HARD PREDECESSORS` line for any real
   blocking task) and split the contested part into a NEW sibling task that carries its own full
   Decision Proposal and starts life directly in `needs input`.

## Key Concepts
- **Vendor-capability drift**: a ticket author (human or a prior automated pass) can conflate
  "provider X does A" with "provider X could plausibly also do B" — especially when A and B are
  adjacent media types (TTS vendor assumed to also do avatar/video). The project's own design
  doc is often the fastest place this gets caught, because design docs get written slower and
  more carefully than a backlog ticket line.
- **Refinement-phase split** (new instance of an existing pattern): the skill document already
  sanctions splitting a TODO-phase task into "shipped PRs for the agent-doable part, comment +
  no-status-change for the human-only part" (see `untracked-prod-service-diagnosis-and-partial-human-only-routing.md`).
  This session shows the analogous move one phase earlier: a BACKLOG task can split into a
  `refined` remainder plus a new `needs input` sibling, each with its own value/effort/
  intent_confidence and its own coherent scope, rather than forcing one status onto a two-part
  ticket.

## Key Relations
- This sits downstream of the skill's own "PREDECESSOR CHAIN ALONE IS NOT AN OPEN DECISION" rule
  (predecessors get a `HARD PREDECESSORS` line, not `needs input`) — that rule assumes the
  ambiguity is purely sequencing. This case shows a SECOND, orthogonal fork can be hiding in the
  same ticket (a vendor-capability choice), which the predecessor rule does not cover and which
  does need the Decision Proposal + `needs input` treatment, just for a carved-out sibling
  instead of the whole ticket.
- Complements `refinement-decision-proposal-not-bare-diagnosis-1573.md`: the new sibling task
  was created WITH its four-part Decision Proposal (context, named options A-D, a recommendation,
  the explicit question) already in its description, per that rule — never send a task to
  `needs input` empty-handed.

## Architecture / Mechanism
Concretely, on task 3154 ("ElevenLabs provider: voice and avatar generation behind
ITtsGenerator"): `docs/agent-sessions.md` in the Sinema repo states plainly, in its own
"Mixed-source production" table and "Open questions" section, that "ElevenLabs does voice, not
avatars" and that the avatar provider is "to be chosen". The ticket's own text nonetheless asked
for an "ElevenLabs avatar implementation". Grounding this against the design doc (one `grep -n
-i avatar docs/agent-sessions.md`) surfaced the conflict before any Done-when checklist was
written around a nonexistent API. The resolution: refine 3154 down to the ElevenLabs TTS
provider only (fully spec-able, unblocked once its real predecessor — task 3177 / PR #45 — merges),
and create task 3399 carrying a full A/B/C/D Decision Proposal (D-ID / HeyGen / Synthesia / defer)
plus a recommendation, started directly in `needs input`.

## Implications for Jengo
- During Phase 2/3 of any refinement that names a specific external vendor/product for a
  capability, spend one grep on the project's own design docs (`docs/*.md`, `README.md`,
  `ARCHITECTURE.md`) for that vendor's name before trusting the ticket's framing — a design doc
  is more likely to be factually current than a backlog ticket line written earlier.
- A "genuine fork" is not always the WHOLE ticket. Before defaulting to "refine everything" or
  "needs input everything", check whether the fork is scoped to a sub-part that can be carved out
  cleanly into its own sibling task, each with a coherent, independently-completable Done-when.
- Creating the sibling task is itself refinement work: it still needs its own
  value/effort/intent_confidence and its own Decision Proposal before it is left in
  `needs input` — do not create a bare stub and call it done.

## Connections to Existing Knowledge
- `refinement-decision-proposal-not-bare-diagnosis-1573.md` (Decision Proposal format)
- `refinement-selfcorrect-needs-input-vs-hard-predecessors-check-precedent-first.md` (predecessor
  chains alone are not a decision fork)
- `untracked-prod-service-diagnosis-and-partial-human-only-routing.md` (TODO-phase split-ticket
  precedent this generalizes)

## Actionable Takeaways
- Add a one-line check to the refinement skill's Phase 2/3: "if the ticket names a specific
  external vendor for a capability, grep the project's own docs for that vendor before drafting
  Done-when."
- When a fork is sub-scoped (not the whole ticket), split rather than blanket-`needs input`: real
  work should not wait on a decision that has nothing to do with it.
