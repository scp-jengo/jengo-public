---
title: A set-membership exemption predicate silently misses an "unconditional source status" exemption rule
source: JengoWork task 750 (jengo-agi comment gate), PR #162 review, 2026-09-07
type: pattern
date_integrated: 2026-09-07
tags: [review-checklist, exemption-boundary, acceptance-criteria, jengo-agi]
relevance_to_jengo: adds a new named check to the REVIEW-dispatch prompt (BuildReviewTaskPrompt in AgentCoordinator.cs) — this exact bug class had already survived two prior merged review rounds on the same task.
---

# Set-membership exemption predicate misses an "unconditional source-only" exemption rule

## Core claim

When a gating predicate is implemented as "fire when EITHER side of a transition is a
member of set S" (a common, natural way to write "does this transition touch a sensitive
category"), an exemption rule phrased by the spec as "leaving status X is exempt, no matter
where it goes" is easy to implement WRONG by relying on X simply not being a member of S —
because that only exempts `X -> Y` when Y is ALSO not in S. The moment Y happens to be a
member of S (which is exactly the scenario the "unconditional" wording exists to guard
against — X moving into the sensitive set), the membership check overrides the intended
unconditional exemption and the gate still fires.

## Concrete instance

`jengo-agi`'s `[COMMENT GATE]` (task 750): `CommentGateLanes = {needs input, feedback,
review, blocked}`. `IsCommentGateRequired(before, after)` fired whenever `before` or `after`
was in that set. The task's own Done-when explicitly listed "anything out of acceptance —
never trigger the gate" as one of four named exemptions, mirroring the owner's own comment:
"from acceptance ... does not need a comment" — a SOURCE-only rule with no destination
carve-out. Because "acceptance" isn't itself a member of `CommentGateLanes`, `acceptance ->
done`/`acceptance -> todo` were already (accidentally) correct — neither side is in the set.
But `acceptance -> review` (or -> needs input/feedback/blocked) was NOT exempt under the
existing code: `CommentGateLanes.Contains(afterStatus)` was true, so the gate fired —
directly contradicting the explicit, unconditional exemption. This shipped through TWO
merged review rounds (PR #135, PR #147) because the existing test suite only ever exercised
`acceptance -> done`, the one case that happens to pass by the membership check's own
accidental correctness, never the case that actually needs the explicit rule.

## Why review missed it twice

The existing tests and both prior reviews checked "does the predicate return false for every
NAMED exempt pair" — and `acceptance -> done` (or `-> acceptance` for the entering side) IS
one of the named pairs, so it passed. Nobody asked the complementary question: "for an
exemption phrased as depending on ONE side only, does it still hold when the OTHER side is
adversarially chosen to be a normally-gating value?" That reframing is what surfaces the gap
immediately — a one-line live probe (`IsCommentGateRequired("acceptance", "review")`)
returned `true` where the spec requires `false`.

## Generalized check

Whenever a review encounters an ALLOW/EXEMPT rule phrased in the spec as depending on only
ONE side of a two-sided comparison ("leaving X is always fine", "anything from Y is exempt",
"once in Z, further moves don't count"), and the code implements it via membership in a
shared set that both sides are checked against, verify the exemption holds even when the
OTHER side is deliberately set to a value that WOULD otherwise trigger the gate. Don't accept
"the named example pairs in the test suite pass" as sufficient — construct the adversarial
pairing yourself (the one-sided-exempt status Ă— a normally-gating value) and check it live,
not just by reading the code. This is a narrower, more mechanical instance of the existing
`PATTERN-CONSISTENCY-VS-EXPLICIT-NEW-AC` and `DOD-ASSERTS-PRE-EXISTING-PROTECTION` checks in
the review prompt — worth a dedicated name because the failure mode (asymmetric exemption
rule flattened into a symmetric set-membership check) recurs specifically in any allow-list/
exemption-list feature, not just status-transition gates (e.g. an IP allowlist meant to
exempt "any request FROM this subnet" implemented as membership-in-a-shared-set on both
source and destination would have the identical shape).

## Outcome this session

Found via a throwaway xUnit probe before forming a verdict (task 750, PR #162, jengo-agi).
Fixed in-session (one-line source-status short-circuit + 5 regression tests) rather than
bouncing back to `todo` for a third round, since the task had already failed live testing
twice on closely related exemption-boundary subtleties and the fix was small, mechanical,
and low-risk. Added as a new named check
(`EXPLICIT-SOURCE-EXEMPTION-VS-SET-MEMBERSHIP CHECK`) to `AgentCoordinator.cs`'s
`BuildReviewTaskPrompt` review checklist.
