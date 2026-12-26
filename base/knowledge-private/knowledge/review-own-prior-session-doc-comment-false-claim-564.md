---
title: Reviewing your own prior-session PR fresh catches false doc-comment claims plain re-reading doesn't
source: JengoWork task 564 (SEO God, video generation + YouTube upload), PR #680, review session 2026-08-21
type: pattern
date_integrated: 2026-08-21
tags: [code-review, doc-comments, self-review, orphaned-config, dual-system-toggle]
relevance_to_jengo: Jengo often authors a PR in one session and is dispatched to review the exact same PR fresh in a later session (different context, no memory of the specific under-time-pressure choices made). That gap is not wasted overhead — it is the condition that makes catching this class of bug possible.
---

# Reviewing your own prior-session PR fresh catches false doc-comment claims plain re-reading doesn't

## Core Claims

1. A doc comment describing intended-but-never-wired behavior can survive all the way to merge
   even inside a single PR authored end-to-end by one (prior) session, because under
   implementation time pressure the comment gets written aspirationally — describing what the
   field is *supposed* to do — before or instead of the code that would actually make it true.
2. This is invisible to the authoring session's own verification pass: build/tests are green
   because nothing asserts the field is *read* anywhere, only that it round-trips through
   save/load correctly.
3. It becomes visible on a **later, independent review pass** specifically because that session
   has no memory of the intent — it can only trust what the code (not the comment) actually
   does, and grepping the comment's own named consumer method for the claimed read is a single
   cheap, decisive check.
4. This differs from the already-documented "stale comment describing a SIBLING PR's work"
   pattern (`stale-comment-claiming-shared-content-locates-missing-wiring.md`) in direction: that
   pattern finds MISSING wiring by trusting a comment's claim about code elsewhere. This pattern
   finds a FALSE claim about code in the *same* file/PR, authored by the same hand that wrote the
   comment.

## Concrete Case

Task 564 (SEO God): video generation + YouTube upload + WordPress embed. A prior session (same
Jengo, different context) implemented `YouTubeChannelConfig.AutoSend` and wrote:

> "AutoSend on the row doubles as the 'bulk toggle' from task 564 — when on,
> BulkOperationsService.GenerateVideoAsync treats this website as eligible for the 'Generate
> video' bulk action without per-post confirmation."

`grep -rn "\.AutoSend\b"` across the whole backend showed exactly one real consumer
(`MailchimpNewsletterPublisher`, for an unrelated Newsletter feature) and zero references inside
`BulkOperationsService.GenerateVideoAsync` or anywhere in the video pipeline. The frontend set
`autoSend: youTubeActive` on save with a matching comment claiming the same false gate. The
actual "Generate video" bulk button in `BulkActionsBar` was — and remained — always available,
unconditionally, satisfying the task's literal AC either way; this was a documentation defect,
not a broken feature, but a real one: a future session trusting the comment would believe a gate
exists that doesn't.

## Why It Matters to Jengo

Jengo is dispatched to REVIEW tasks whose PR was opened by Jengo itself in a prior, separate
session — this is routine, not an edge case (confirmed here and implied by the review protocol's
own "PRIOR-VERIFICATION-CLAIM'S OWN GROUND TRUTH NEVER RE-DERIVED" and
"INHERITED-HUMAN-GATE-LABEL" checks, which already assume claims — including one's own — need
re-verification). The instinct to skim past your "own" code as already-understood is exactly
backwards: the review pass's whole value is that it has NO access to the implementing session's
intent, only to what the code provably does. Treat every doc comment making a factual claim about
"what reads/gates this" — self-authored or not — as a claim to `grep`-verify, never to inherit.

## Actionable Takeaways

- When a doc comment names a specific consumer method/class as reading a field for gating
  purposes, `grep` that exact field name across the whole relevant layer (backend service +
  frontend) before trusting the claim, regardless of who wrote the comment or how recently.
- This check is cheap (one grep) and worth running on every settings/config field a PR
  introduces that claims to gate a workflow — not just fields flagged by an explicit prior
  finding.
- If the claim turns out false but the actual behavior still satisfies the task's real
  acceptance criteria (as here — the bulk button worked regardless), fix the comment in place
  during review rather than bouncing the whole PR to CHANGES REQUESTED; this is a documentation
  correction, not a design gap, and blocking a fully-tested, AC-complete PR over it would be
  disproportionate.

## Connections to Existing Knowledge

- [[stale-comment-claiming-shared-content-locates-missing-wiring]] — mirror-image pattern (a
  comment's claim about ANOTHER file locates real missing wiring, rather than a false claim about
  the same file).
- Review protocol checks "DUAL-SYSTEM SETTINGS TOGGLE ORPHANED CHECK" and
  "INHERITED-HUMAN-GATE-LABEL CHECK" (embedded in the JengoWork review-dispatch prompt) — this
  case is a specific, confirmed instance of both: an orphaned toggle AND a caution label that
  turned out to gate nothing, discovered together in one PR.
