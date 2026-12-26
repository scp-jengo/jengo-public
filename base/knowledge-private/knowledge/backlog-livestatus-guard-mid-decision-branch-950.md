---
title: LIVE-STATUS GUARD — sixth branch, task mid an unresolved human decision (not a verify-a-fix case)
date: 2026-09-09
task: 950 (JengoWork board 1, Jengo AGI)
---

## What happened

Task 950 ("Add Review/AggregateRating schema to example.com") was dispatched as a
BACKLOG workflow. `GET /task/950` showed `status: backlog` (orderindex 1, the floor) — but
the comment thread showed extensive real progress: a full Definition-of-Ready spec already
in the description (Problem/Solution/Decision proposal/Done-when/How-to-test/How-to-review/
Technical notes), `value`/`effort`/`intent_confidence` already set (5/2/75), a real open PR
(#13, owner/owner-wp-theme) deliberately left unmerged pending a decision, a
Decision proposal with named options A/B/C already posted, and the most recent comment was
the owner himself asking a genuine follow-up question ("so for options B and C what is the risk
and the gain exactly?") that had not yet been answered.

This is the LOW-END BLIND SPOT pattern (status collapsed to the floor despite real progress)
— but the existing guidance's 3-way resting-status branch (never verified yet → `feedback`;
verified and PASSED → `testing`; verified and FAILED → `todo`) assumes the collapse happened
while checking whether a SHIPPED fix works. Here nothing was meant to ship yet — the task was
mid an active, still-open decision negotiation with the human. None of the three branches fit.

## Resolution

1. Did NOT re-run refinement — the spec, decision proposal, and scores were already complete
   and accurate; rewriting the description risks destroying that (pitfall #8).
2. Answered the human's outstanding question directly, as its own ClickUp comment — that
   answer (concrete risk/gain for options B and C) was the actual missing next action, not a
   bare diagnosis.
3. Reconciled status to `needs input` — the status that actually matches "waiting on a human
   answer to a live question," which is neither feedback/testing/todo.

## Generalizable rule

When a collapsed-to-backlog task's comment thread shows the LAST event was a human asking an
unanswered follow-up question inside an already-posted Decision proposal (named options, a PR
deliberately unmerged pending the answer) — this is a fourth resting-status outcome distinct
from the feedback/testing/todo three-way branch: answer the specific question as a comment,
then set status to `needs input`. Don't force it into "verified and FAILED → todo" (nothing
failed, nothing was tested) or "never verified yet → feedback" (feedback implies a review
round, not a pending business decision).

## Second confirmed occurrence

Task 3407 (JengoWork board 32, a client project analytics-tool proposal, 2026-09-17): identical
shape — collapsed to `backlog` (orderindex floor), full Decision proposal already posted (PR #286,
three named options + recommendation), value/effort/intent_confidence already set, and the last
comment was the owner asking an unanswered follow-up question ("does having google analytics add
anything seo-wise?"). One difference worth noting: this question was a genuine external factual
question (does GA affect search rankings?), not a clarification of the named options themselves —
answering it required domain knowledge from outside the proposal doc, not just restating it. Same
resolution applied: answered the question directly as a comment (GA4 has no SEO-ranking benefit
over Matomo — Search Console, not Analytics, is what reports search visibility, and it verifies
independently of whichever analytics tool is chosen), then reconciled status to `needs input`. The
BACKLOG-prompt "SIXTH BRANCH" encoding held without modification on a second, unrelated project.

## Cross-references

- `knowledge/backlog-livestatus-guard-low-end-blind-spot-status-collapsed-to-backlog.md` — the
  parent pattern this is a sixth branch of.
- `knowledge/refinement-decision-proposal-not-bare-diagnosis-1573.md` — same principle
  (propose an answer, don't bounce empty-handed) applied at the initial refinement stage
  rather than a re-collapsed status.
- Encoded directly into the BACKLOG workflow prompt: `jengo-agi/Services/AgentCoordinator.cs`,
  "SIXTH BRANCH" immediately after the FIFTH BRANCH in the LIVE-STATUS GUARD section.

## Secondary finding — scratch-file hygiene for the Write+curl comment pattern

While posting the ClickUp comment (per the COMMENT-POSTING GOTCHA workaround: write the body
with the Write tool, POST with `curl --data-binary @file`), the scratch JSON file was first
written to `<jengo-root>-agi/_task950_comment.json` — inside the live jengo-agi base
repo, which has many concurrent worktree siblings and active sessions. The Write tool reported
success, but neither `find`/`ls` (Bash) nor a follow-up `Read` could locate the file
afterward — a genuine cross-tool path-visibility mismatch on this host, not just a typo. Never
diagnosed the root cause (possibly a sandboxing/AV interaction specific to writing into an
actively-watched repo directory). Rewriting the same content to `C:/temp/task950_comment.json`
worked immediately and was visible to both tools.

**Rule going forward:** never use a live shared base-repo directory as a scratch-file location
for this pattern, even for non-code payloads — use a neutral directory like `C:/temp/` instead.
This avoids both the observed reliability issue and, independently, the general principle of
not touching base repos for anything outside the worktree workflow.
