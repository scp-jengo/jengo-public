---
title: Audit-derived security ticket's own "what the code checks" claim can be wrong — verify the capability mapping directly
source: task 869ecnnyg (a client Insights, H6 from security audit 869eckpa0)
type: pattern
date_integrated: 2026-08-01
tags: [clickup-refinement, wordpress, security, capability-mapping, audit-verification]
relevance_to_jengo: extends pitfall #6 (verify ticket-claimed counts) to ticket-claimed CAUSAL/mechanism claims, specifically for security-remediation tickets sourced from another audit ticket
---

# Audit-ticket mechanism claims need the same verification as audit-ticket counts

## Core Claim

A security-audit finding that says "capability X is unnecessary because Y is what the code actually checks" is itself an unverified claim until the refining agent reads the actual `register_post_type`/`register_taxonomy` capability mapping (or equivalent). The audit report format (file:line citations, confident prose) reads as verified — but the *mechanism* clause can be wrong even when the *grant* clause (the line number, the capability name) is accurate.

## What Happened

An audit-derived ticket (H6 in a security audit) stated that a service role was granted an over-broad administrative capability, claimed "required for taxonomy term management via REST API." The finding said this was false, and that the real gate was the role's own custom capabilities "defined immediately below and... what the taxonomy code actually checks."

Reading the actual registration code (`register_taxonomy`, `register_post_type`) showed the audit's mechanism clause was ALSO imprecise:
- The taxonomy registration mapped the term-management capabilities explicitly to a generic low-privilege capability, NOT to the custom capabilities the audit named.
- The post type registration had no capability override at all, so it used WordPress's default mapping, NOT the custom capability family.
- A repo-wide grep confirmed the custom capability strings appeared ONLY in the grant itself, never in a `current_user_can()` call anywhere in the codebase.

So the custom capabilities the audit named as "what actually gets checked" were, in the current code, dead/vestigial. The audit's grant citation (file:line, capability name) was accurate; its mechanism explanation was not.

## Why This Didn't Block the Fix

Removing the over-broad capability was still safe to spec, but for a DIFFERENT reason than the ticket stated: the sync routes authenticate via a shared-secret comparison and never call `current_user_can()` at all, so the role's capabilities were irrelevant to that path regardless. A separate, more severe authentication-design concern was already independently caught by the SAME audit as its own ticket, so no new escalation was needed, just an accurate, correctly-scoped refined spec that doesn't overstate what this one ticket's fix closes. (The sibling audit findings table lived on the audit's own PR branch, not merged to develop; it had to be fetched directly with `git fetch` + `git show`.)

## Actionable Takeaway (Protocol Change)

When refining a security ticket whose finding asserts "capability/check X is what actually gates behavior Y" (not just "capability X was granted at line N"), verify the mechanism, not just the grant: grep for X used in an actual `current_user_can()`/equivalent call, and separately confirm the registration (`register_post_type`/`register_taxonomy`/route `permission_callback`) really wires X to that check. A citation-rich audit can still get the causal mechanism wrong even when the grant line number is correct — this is a distinct failure mode from the grant itself being mis-cited.

This is additive to the already-documented "read the full audit report for cross-references" habit ([[refinement-security-audit-batch-follow-up-tasks-pattern]]) — that pattern gets you the sibling-ticket map; this one gets you whether THIS ticket's own stated reasoning is actually true before it's carried into the refined Done-when/Technical notes verbatim.

## Connections to Existing Knowledge

Extends `knowledge/refinement-verify-ticket-counts.md` (pitfall #6) from numeric/boolean claims to causal/mechanism claims. Complements `knowledge/security-remediation-done-status-can-silently-regress.md` (verify a *closed* security ticket's claim against current code) — this is the sibling case: verify an *open* security ticket's claim against current code, before drafting the refined spec around it. See also [[refinement-security-audit-batch-follow-up-tasks-pattern]] for the sibling-cross-reference habit this complements.

## Actionable Takeaways for Jengo

- When a Technical notes section names "the real fix is safe because mechanism M doesn't depend on capability C," confirm that's actually cheap to verify (a few greps) before asserting it as fact in the refined ticket — don't just repeat the source ticket's own assertion.
- When multiple audit-derived tickets share a list, a quick read of the full audit report (not just the ticket being refined) is worth the extra minutes — it tells you what's already covered elsewhere and prevents either duplicate escalation or an accidentally-overstated scope in the ticket you're refining.
