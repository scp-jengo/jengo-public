---
title: A human tester's open "scope question" comment can already be answered by the ticket's own Done-when text — don't treat it as an unresolved needs-input blocker
source: task 869egbvqp (a client Insights, Flat content pages About/History + Contact, PR #1061 merged)
type: pattern
date_integrated: 2026-08-17
tags: [a client-platform, clickup, qa, scope, done-when, deferred-scope]
relevance_to_jengo: prevents an agent from either (a) implementing out-of-scope work to silence a tester's open question, or (b) parking a fully-done task at needs-input because a comment merely raised a question rather than filed a real blocker
---

# QA scope questions are not automatically blockers — check the ticket's own Done-when first

## Core Claims

1. On task 869egbvqp, a human tester (a team member) wrote a detailed test checklist and, at the end,
   flagged: *"the ticket also asked for a team section with bios and a photo, and possibly a blog...
   if the owner counts them in 'Done when', this needs a follow-up task rather than a fail."* This
   reads like an open question requiring a human decision.
2. It wasn't actually open. The task's own explicit "Done when" line reads: *"About/History and
   contact are live in the standard page structure"* — no mention of the team section or blog. The
   "Solution" prose mentions a team photo as a nice-to-have, but the ticket's own acceptance bar
   (the line literally labeled "Done when") does not require it. The implementer's original PR
   comment had already reasoned this identically: *"the task's own 'Done when' only requires
   About/History and Contact, not the team block."*
3. The correct read: a tester's rhetorical/hedging question in a comment does not override the
   ticket's own written acceptance criteria. When a comment poses a question the ticket text already
   answers, answer it explicitly in the response rather than treating it as a live ambiguity that
   needs a fresh human decision (`needs input`) or that must be implemented to be safe.

## Key Relations

- This is the mirror image of `DEFERRED-SCOPE FOLLOW-UP MUST BE FILED, NOT JUST PROMISED` (see the
  AGI TODO-task prompt, and `github-actions-flush-left-heredoc...`-adjacent "promise != action"
  pattern): a PR/comment promising a deferred item ("will file a follow-up") is not itself an action
  and must be turned into a real ClickUp task before the parent task is considered closed on that
  point. Here: filed follow-up task 869ek047t ("About page: add team section (bios + photo)") at
  `needs input`, since it depends on real names/photos only the owner can supply and cannot be
  fabricated (see `identity-bearing-starter-content-never-fabricate-even-with-live-access` memory).
- Distinguish a real scope AMBIGUITY (the ticket text is genuinely silent or contradictory — route to
  `needs input`) from a tester's OPEN QUESTION that the ticket text already resolves (route normally,
  state the resolution in the consolidating comment, no `needs input` needed).

## Implications for Jengo

- When a QA/reviewer comment poses a "should this count as Done?" question, always re-read the
  ticket's own explicit Done-when/acceptance-criteria line before treating it as unresolved. If the
  ticket already answers it, say so plainly in the response comment (don't leave it hanging for a
  human to re-derive) and proceed with the routing the rest of the evidence supports.
- Don't let an open-sounding tester question by itself pull a task into `needs input` when nothing
  about the actual Done-when is ambiguous — that just adds an unnecessary human-decision hop to an
  otherwise-shippable task.
- Still file the deferred item as a real follow-up task if the implementer's own comment promised
  one — resolving the scope question doesn't waive that obligation.

## Connections to Existing Knowledge

- `a client-the hosting provider-ftp-ban-status-fluctuates-869ej11zv.md` — same task, unrelated axis (live-deploy
  blocker vs. scope-question resolution); both applied together to route 869egbvqp to `testing`.
- `identity-bearing-starter-content-never-fabricate-even-with-live-access` (memory) — why the team-
  section follow-up task was filed at `needs input` rather than agent-authored with placeholder names/
  photos.
