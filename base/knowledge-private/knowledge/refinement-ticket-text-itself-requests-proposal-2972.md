---
name: refinement-ticket-text-itself-requests-proposal-2972
description: A backlog ticket whose own body says "show me a proposal" / "I'm not sure what's possible" is a standalone needs-input trigger, distinct from an investigation-discovered technical fork
metadata:
  type: knowledge
---

# Ticket text itself asking for a proposal is its own needs-input trigger

Task 2972 (TaskManager/JengoWork board 3): "paste an image into a task instead of
downloading and re-uploading it... I'm not sure what is possible, show me a proposal."

The existing refinement protocol's Decision Proposal mechanism
(`knowledge/refinement-decision-proposal-not-bare-diagnosis-1573.md`) is framed around a
fork *discovered during investigation* (e.g. two production-config approaches, or which
of several overlapping tickets to build against). This ticket is a different, simpler
trigger: the requester explicitly asked for options before committing to an approach,
inside the ticket body itself, with no investigation needed to surface the fork.

**Distinguishing test:** if the request's own wording is "show me a proposal" / "I'm not
sure what's possible" / "what are my options" rather than "build X", treat that as an
explicit needs-input trigger on its own — do not silently pick one implementation and
write a normal refined spec for a TODO-dispatch agent to build unilaterally. That would
defeat the point of the ask (the requester wants to choose the UX/approach, not receive
a fait accompli).

**What to still do before moving to needs input:** the investigation work is not
skipped — do the codebase research (what exists, what's missing, real file:line
citations) exactly as normal, write the Problem/Solution/Done-when/How-to-test spec
Technical notes section, THEN write the 4-part Decision proposal (context, named
options with real tradeoffs, a recommendation, and an explicit question) as a comment,
and only then move to `needs input`. For task 2972: backend attachment upload already
existed complete (`AttachmentsController.cs`), but no paste/drop handling or Tiptap
image extension existed on the frontend at all — that grounding is what let the 4
options (paste-to-embed / attachment-only-paste / both / button-only) each get a
real cost/tradeoff line instead of a guess.

**Score-gate sequencing used:** description-only PUT first (re-GET to confirm no
mojibake and status still `backlog`), THEN a separate `status: "needs input"` PUT
(re-GET to confirm it stuck), THEN `value`/`effort`/`intent_confidence` together
(re-GET to confirm status did not auto-advance past `needs input`). Confirmed on this
task: setting value+effort+intent_confidence while already at `needs input` did not
trigger any further auto-advance — the documented auto-advance risk
(`jengowork-put-description-value-effort-auto-advances-backlog-to-refined-392.md`) is
specifically a `backlog`-state phenomenon tied to the description field, not a general
side effect of setting score fields.

See also [[refinement-decision-proposal-not-bare-diagnosis-1573]].
