---
title: A ClickUp comment can cite a knowledge-repo doc path as "the full writeup" that was never actually committed
task: 869etvab8
date: 2026-09-02
---

# Comment-cited document path is a claim to verify, not a fact to inherit

Task 869etvab8 (a client Insights, "Decide payments: WooCommerce vs existing Stripe
integration") is a pure research/recommendation deliverable — no PR, no code diff. A prior
session (2026-09-01) posted two ClickUp comments with the full recommendation text, and the
second ("RECOMMENDATION READY") comment said: "Full document:
jengo-knowledge-private/proposals/2026-09-a client-payments-decision/RECOMMENDATION.md".

That file did not exist anywhere in the repo — not committed, not untracked in the working
tree, not present on any branch (`git log --all -- "*RECOMMENDATION*"` returned nothing).
The prior session apparently composed the comment intending to also write the file, but
never did (or wrote it somewhere that never got committed/pushed in this shared repo).

## Why this matters

This is the same failure class as [[feedback-memory-shipped-titles-need-live-verification]]
(a memory/comment claiming "shipped" needs live re-verification) but narrower and easier to
miss: the comment's SUBSTANTIVE content (the recommendation itself) was actually complete
and accurate — only the supplementary "see the full doc here" pointer was fabricated/stale.
A reviewer who only reads the comment text (which is thorough and well-reasoned) has no
reason to doubt the file reference; it reads exactly like a normal "see attached" pointer.

## Detection

For any ClickUp comment (or PR description, or AGENT_PROGRESS.md entry) that cites a
specific file path in a knowledge/proposals/reports repo as evidence a larger writeup
exists, do a cheap existence check before trusting it:
```
git log --all --oneline -- "*<filename>*"
ls "<claimed path>"
```
Both empty means the file was never committed anywhere — treat the claim as unverified, not
as "the doc exists but I haven't read it."

## What we did

Rather than just flagging the discrepancy, re-verified the recommendation's own factual
claims against the live codebase (PR #739/#753 merge state, whether two previously-flagged
payment-gating gaps from an earlier code-review round — see
[[review-parallel-implementation-path-ungated-869ebn59q]] and
[[review-api-key-bridge-role-not-verified-869ebn59q]] — had since been fixed, whether the
named blocker tasks 869ehaacd/869ecrqby/869ebn59q were in the states claimed), confirmed
everything else checked out, then wrote and committed the actually-missing document using the verified
content, and posted a consolidating comment. This is the general pattern for this failure
mode: don't just flag "the reference is broken" — verify the underlying substance is still
sound, complete the promised artifact, and move on.
