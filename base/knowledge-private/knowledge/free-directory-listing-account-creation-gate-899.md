---
title: A "free" third-party directory listing task still needs the same pre-implementation human go-ahead gate as a paid/outreach marketing task
source: JengoWork task 899 (board 1, Jengo AGI board), [AI-SEO] example.com santaclaude.nl specialist profile
type: pattern
date_integrated: 2026-08-28
tags: [orchestration, human-in-the-loop, needs-input, ai-seo, directory-listing, account-creation-gate]
relevance_to_jengo: sixth variant of the pre-implementation human go-ahead gate family — "no cost" is not the same test as "no external account + no published identity content", and AI-SEO/citation-building tasks will keep generating this exact shape
---

# Free directory signups are still an account-creation + identity-publishing gate, not agent-doable code work

## Core Claims

1. `refinement-marketing-growth-ticket-budget-and-outreach-gate.md` already establishes that
   recurring real-money spend and external brand-outreach are pre-implementation gates. Task 899
   showed the SAME gate fires even when there is no money involved at all: "create a free
   specialist profile on santaclaude.nl" still requires (a) registering a brand-new third-party
   account (`/auth/register?role=provider`, real email + password) and (b) publishing a public
   bio/identity under the owner's real name and business (a client project) — both outward-facing,
   hard-to-reverse-in-spirit actions per CLAUDE.md's harness-level guidance on confirming before
   publishing content that a third party may cache/index.
2. "Free" is not the discriminator for whether this class of task is agent-doable. The real
   discriminator (matches the existing gate family) is: does completing this require (i) a NEW
   external account under the brand's identity, or (ii) publishing content that represents the
   brand/person publicly, without an existing, already-approved credential/content baseline? If
   yes to either, gate it — regardless of cost.
3. This ticket was a re-file of a closed predecessor (#860) that named the exact same action item
   and got closed without the profile ever being created — direct evidence that "close the ticket"
   and "the manual signup happened" are different events, and that leaving this class of task to
   silently need-a-human without a clear trail just makes it recur under a new ticket number.
4. The agent-doable core still exists and should be shipped, not skipped: verifying the listing is
   still absent (WebFetch the live directory page), checking vault for any pre-existing account
   credential (turns "does an account exist" from a guess into evidence — 0 results = no account
   anywhere), and drafting the actual profile content (specialisms, bio, links) grounded only in
   already-known facts (never fabricate credentials, city, or claims not already documented) so
   the human's remaining step is a 30-second confirm/adjust + the actual signup click-through, not
   a blank page.

## Key Concepts

**Account-creation + identity-publish gate** — the sixth variant of the pre-implementation-human-
go-ahead family (after: multi-option product decision, third-party OAuth API access, pure
business/architecture decision, recurring real-money spend, external brand outreach). Trigger:
completing the task's Done-when requires a NEW third-party account under the brand's name/email,
or publishing real personal/business content externally, with no existing approved baseline.
Cost (free vs. paid) does not exempt a task from this gate — outward-facing identity publication is
the risk, not the price tag.

## Implications for Jengo

- When an AI-SEO/citation/directory-listing task's Done-when is "get listed on X", treat it as
  gated by default unless a vault credential for that exact site already exists (proof the human
  already opted into that specific external service) or the task explicitly says content/account
  already exists and just needs updating.
- Still do the free/agent-doable prep every time: confirm current listing status live, check vault
  for an existing account, and draft the actual submission content from already-known facts. This
  is what makes the `needs input` routing a fast human decision instead of a dead end.
- Don't let a closed predecessor ticket be read as "this was resolved" — for a manual/outreach
  action item, only a live re-check of the external site (not the ticket's own closed status)
  proves whether the action actually happened.

## Connections to Existing Knowledge

- Direct sibling of `refinement-marketing-growth-ticket-budget-and-outreach-gate.md` (adds: zero-
  cost signups still gate on account-creation + identity-publish, not just recurring spend/outreach
  messaging).
- Same family as `todo-task-own-dod-requires-pre-implementation-human-goahead.md`.
- Related citation-building context: `seo-god-citewp-competitive-analysis-cite-score-790.md` (same
  general AI-visibility/citation-building task class this board generates).

## Actionable Takeaways

- On any "[AI-SEO] ... get listed on <directory>" ticket: WebFetch the directory to confirm the
  listing is genuinely still missing and to learn the exact signup mechanism (registration vs.
  a contact-first flow), vault-search for an existing credential, draft the content, then route to
  `needs input` with the draft attached — don't attempt the account creation/publish step
  autonomously even when the signup itself costs nothing.

## Update 2026-08-29 — 3rd re-file (task 942), consolidation alone does not stop the re-filing

Task 942 re-filed the exact same santaclaude.nl action item a THIRD time, months after #899 was
already dedupe-consolidated into #860 (obsolete status, "canonical task" note posted). This proves
a gap in the pattern above: marking a duplicate ticket obsolete and leaving the canonical ticket at
`needs input` only stops that ONE ticket from re-queuing — it does nothing to stop whatever upstream
AI-SEO audit/monitoring process keeps re-detecting the same live gap (no listing yet, because the
human step still hasn't happened) and filing a brand-new ClickUp task ID for it. The re-file looked
completely fresh (0 comments, `todo` status) and would have driven a 3rd blank re-draft of the same
profile content if the CROSS-TASK-TRACKER SIBLING-DUPLICATE search hadn't found #860/#899 by title
keyword.

**Consolidation must include actively searching for a matching still-open canonical ticket before
re-drafting anything** — do not treat "0 comments on this task ID" as proof of a clean slate for
this class of recurring human-action item. If a canonical ticket already exists at `needs input`
with a ready draft, don't re-invent the draft: post a short cross-reference comment on both tickets
(new → canonical, canonical ← new) and set the new ticket to the same status the canonical one
already carries. The real fix for the infinite re-filing lives one level up, outside ClickUp
entirely: whatever generates these AI-SEO "still not listed" tickets needs to check for an existing
open ticket on the exact same directory/URL before filing a new one — that's a job for the
generating process/prompt, not something a per-task agent session can fix from inside the ticket.

## Connections to Existing Knowledge (update)

- `saas-comparison-directory-listing-is-human-only-business-account-action-767-768-911.md` — same
  gate family, same "keeps getting re-filed" failure mode on a different set of directories
  (G2/SoftwareWorld/CB Insights), also a 3rd+ occurrence.
