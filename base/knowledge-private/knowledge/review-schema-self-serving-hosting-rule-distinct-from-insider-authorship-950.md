---
title: Google's "self-serving review" rich-result exclusion is about WHO HOSTS the schema, not WHO WROTE the review - a distinct fact from the insider-authorship check
source: JengoWork task 950 (example.com), answering the owner's direct follow-up question after the decision-proposal reply on the same task
type: pattern
date_integrated: 2026-09-09
tags: [structured-data, seo, google-guidelines, review-schema, testimonials, needs-input, owner]
relevance_to_jengo: extends insider-testimonial-review-schema-anti-pattern-recurs-cross-site-950.md and clickup-decision-proposal-followup-question-not-clean-answer-1793.md
---

# Self-serving-review hosting rule is separate from, and stricter than, the insider-authorship check

## Core Claim

Google's structured-data guidelines exclude "self-serving reviews" - any Review/
AggregateRating markup hosted and controlled by the entity being reviewed, on its
own site - from earning star rich results in search, **since a 2019 policy
change, regardless of how genuine the review is or who wrote it**. This is a
different axis from the insider-authorship check already documented in
`insider-testimonial-review-schema-anti-pattern-recurs-cross-site-950.md`:

- Insider-authorship check: is the REVIEWER independent of the business (not an
  employee/founder/operator/family member)?
- Self-serving-hosting rule: is the review PLATFORM independent of the business
  (not the business's own website)?

A review can pass the first check and still fail the second. On task 950, the owner
argued Client B is a genuine paying client (not an insider) and asked
whether reviews need to be published on Google/Trustpilot first to "count." The
honest answer combines both rules: the client's authorship is clean, but hosting their
review as schema on example.com itself still would not earn search stars,
because the self-serving-hosting rule applies independent of authorship. Only a
genuinely third-party-controlled platform (Google Business Profile, Trustpilot -
tasks 1446/1447 on this same board) makes stars achievable.

## Why this matters for Jengo

Every "add Review/AggregateRating schema to <client site>" task on this board
carries this same fork, because none of the owner's client sites currently have
third-party review platforms set up. Before proposing option B/C (schema for
some/all self-hosted quotes) as if it unlocks rich results, name explicitly that
it does NOT - the only benefit of self-hosted schema is machine-readability for
non-Google consumers (AI/LLM overviews, other engines), not search star display.
Recommending self-hosted schema as if it were a path to search stars would be
actively misleading the human making the decision.

## Confirms an existing pattern

This is the second confirmed occurrence (after task 1793) of the exact scenario
`clickup-decision-proposal-followup-question-not-clean-answer-1793.md` describes:
a decision-proposal reply that is a clarifying question, not a letter answer.
The prescribed response there - answer on the merits with domain knowledge,
re-state the proposal updated for the new information, re-route to `needs
input` - worked cleanly here too, on a different site and a different specific
question. Treat that doc's procedure as validated, not site-specific.

## Actionable takeaway

When drafting a Review/AggregateRating decision proposal (any client site), always
separate and state BOTH axes explicitly: (1) is each quote's author independent
of the business, and (2) is the hosting platform independent of the business. A
proposal that only addresses one axis will produce exactly the kind of follow-up
question the owner asked on task 950.

## Connections

- `insider-testimonial-review-schema-anti-pattern-recurs-cross-site-950.md` -
  the authorship axis this doc's hosting axis complements.
- `clickup-decision-proposal-followup-question-not-clean-answer-1793.md` - the
  procedural pattern (answer the question, don't re-diagnose or bounce blank)
  this session followed, now confirmed on a second task/site.
- `a client project-review-schema-reverses-explicit-human-instruction-1793.md` -
  origin case for the insider-authorship check.
