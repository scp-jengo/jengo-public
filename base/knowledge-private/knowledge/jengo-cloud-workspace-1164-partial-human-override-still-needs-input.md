---
title: A human reply unblocking ONE gated action does not clear every human-only Done-when item on the same task
source: JengoWork task 1164 (Jengo Cloud Workspace, "AV + verwerkersovereenkomst laten opstellen"), 2026-09-19
type: pattern
date_integrated: 2026-09-19
tags: [pre-implementation-human-goahead-gate, needs-input, legal-docs, human-override]
relevance_to_jengo: refines the existing PRE-IMPLEMENTATION HUMAN GO-AHEAD GATE CHECK / HUMAN-OVERRIDE EXCEPTION used on every TODO-dispatch prompt
---

# Partial human override on a multi-gate task

## Core Claims

1. A task's own technical notes can name a human decision that "blocks start"
   (here: "jurist-selectie en budget = beslissing the owner (blokkeert start)"), while its
   Done-when list separately names OTHER human-only items further downstream (a signed
   AV, in this case).
2. When the human later replies to unblock the task ("can you write the document"),
   that reply answers the FIRST gate (permission to start doing agent-doable work) —
   it does not automatically answer every other gate the Done-when list names.
3. The existing HUMAN-OVERRIDE EXCEPTION guidance ("a later human comment overrides the
   block, proceed with the normal implementation flow... to review/testing") is written
   for a single-gate task where override = full unblock. It under-specifies what to do
   when the SAME task has a second, structurally different gate (a physical/legal act no
   agent can perform, like signing a contract) that the human's reply never addressed.

## Key Concepts

- **Start-gate vs. completion-gate.** A task can have a gate on STARTING work (needs a
  go-ahead/budget/selection decision before an agent may act at all) that is separate
  from a gate on COMPLETING the Done-when list (a step only a human/lawyer can literally
  perform, e.g. signing). Overriding the start-gate says nothing about the
  completion-gate.
- **Best-effort default under a completion-gate.** When the completion-gate cannot be
  cleared by an agent under any circumstance (a real ink/e-signature, a licensed
  professional's review), the correct move is still to produce the best possible
  agent-doable artifact (a full draft) toward that Done-when item, not to skip it —
  this mirrors the existing DESIGN-DECISION GATE guidance ("implement your recommended
  default, document the reasoning, route to needs input for sign-off").

## Key Relations

- Human override of a start-gate + a task with a completion-gate further down its own
  Done-when list → still route the final status to `needs input`, not `review`/`testing`,
  even though real, substantive work was completed and pushed as a PR this session.
- The `needs input` comment should explicitly separate "what I could do and did" from
  "what only you/a professional can do" — the split itself is the useful output, not
  just the draft.

## Architecture / Mechanism

On task 1164: the owner's own earlier "blokkeert start" framing was overridden by his
later "can you write the document" reply — that authorized drafting the AV, DPA
template, sub-processor list, liability clauses, and AVG role split. But the task's own
Done-when list separately requires "Er ligt een **getekende** AV klaar" (a SIGNED AV) —
no reply unblocked that, because it structurally can't be: only a human/lawyer can
review and sign a contract. Routing: implement the drafts, open/mark-ready a PR, then
`needs input` with the concrete remaining decision points named (lawyer selection,
budget, missing company facts, actual signature).

## Implications for Jengo

When a TODO-dispatch task has BOTH a start-gate AND a completion-gate (common on
"produce a legal/compliance/contractual deliverable" tasks), a human override comment
must be read narrowly — check which specific gate it addresses — rather than treated as
a blanket license to run the task through to `review`/`testing`. The existing
CRITICAL CORRECTION / DESIGN-DECISION GATE guidance on the TODO prompt already gets this
right for a SINGLE gate; this note is the connective tissue for the two-gate case.

## Connections to Existing Knowledge

- Builds on the PRE-IMPLEMENTATION HUMAN GO-AHEAD GATE CHECK and its HUMAN-OVERRIDE
  EXCEPTION (both already embedded in the TODO-dispatch prompt).
- Sibling to `stalled-design-decision-gate-resolve-with-documented-default-749.md` and
  its "Update 2026-08-27" CRITICAL CORRECTION — same "implement default, don't
  self-approve the sign-off" shape, but here the sign-off is a literal legal signature,
  not a design review.

## Actionable Takeaways

- On any task naming BOTH a start-condition and a completion-condition tied to a human
  (jurist review + signature, in this case), treat them as independent gates. A reply
  that clears one does not imply the other is cleared.
- Still do the full agent-doable work toward the gated Done-when item (a complete draft,
  not a stub) — the value of a `needs input` routing here is a near-final artifact plus
  a short, concrete decision list, not a blank page.

## Update 2026-10-22 (second TODO dispatch): once the human explicitly defers the completion-gate, `review` is right, not a second `needs input`

The task was back at `todo` after round one parked it in `needs input`. the owner had answered
three more times: 09-23 "can the documents be turned into a pdf and attached here", 09-27
(the lawyer + budget decision restated), 09-30 "jurist budget is er nog niet, maak jij
eerst een concept". Read narrowly: the 09-30 reply DEFERS the completion-gate (lawyer,
budget, signature) and tells the agent to proceed with a concept. A second `needs input`
would re-ask a question he already answered and re-seed the loop.

What round two did and why it differs from the rule above:
- The `needs input` route in this note applies while the human has NOT answered the
  completion-gate. After an explicit "no budget yet, concept first" the concept itself is the
  deliverable: finish it, move to `review`, and put the human-only items (lawyer, budget,
  [TBD] company facts, signature) in the comment's last paragraph instead of in the status.
- implementation_confidence went 80 -> 62: drafts complete, but legal correctness unreviewed
  and the signed AV cannot be delivered by an agent.
- The round-one miss was the PDF the owner asked for: round one parked the task before he asked,
  and nothing re-dispatched it until the status flipped back to `todo`. Check the newest human
  comments for an unfulfilled request, not only for the gate.

Mechanics worth reusing:
- PR #77 was 64 commits behind develop; the only conflict was AGENT_PROGRESS.md (both sides
  appended). Resolved by taking develop's file and appending the 1164 entry, then checking the
  diff against develop was pure addition (14 insertions, 0 deletions).
- Drift trap: a draft written weeks earlier misses what landed on develop since. Here
  docs/byo-vps.md (customer-owned VPS) and docs/chatgpt-app.md (customer-owned OpenAI/Codex
  login) added two new "third parties that are NOT our sub-processor" cases. Re-read develop's
  new docs for new parties before regenerating a legal deliverable.
- PDF without pandoc/wkhtmltopdf: python `markdown` (tables ext) -> HTML -> Playwright
  `page.pdf()` with a footer template; `fitz` renders pages to PNG for a visual check. Upload
  via create_attachment_upload + curl PUT (the PUT response already reported `completed`).
- The `completion_evidence` gate refused the move to `review` (missing `pr_or_attachment`)
  although the PR title carried the task id and the PDF was already attached;
  `get_task_github_refs` said `configured:false`. `add_github_reference` with the PR URL
  cleared it. Same family as the coachos 5827 note (link the PR before the status PUT).
- The dispatch's truncated "known project context" list did not include THIS note. For a
  re-dispatched task, grep knowledge/ for the task id before drafting anything.
