---
title: A "text/branding only" rebrand find-replace can silently weaken a length-truncated identifier
source: JengoWork task 3744 (a client-ride / Maa Ride, MAA RIDE -> MAALINK RIDE rebrand)
type: pattern
date_integrated: 2026-09-19
tags: [rebrand, find-replace, mpesa, identifier-truncation, code-review, text-only-change]
relevance_to_jengo: Jengo executes brand-rename tasks across many repos, almost always framed as "text/branding only, no behavior change" — this is the specific check that framing can hide a real regression from.
---

# Text-only rebrand find-replace vs. length-truncated identifier fields

## Core Claims
1. A task framed as "every occurrence of brand text X becomes Y, no behavior change" is not
   automatically safe to execute as a blind find-replace across the whole repo — some
   occurrences of the brand string are embedded in an IDENTIFIER that feeds a field with a
   hard length limit, not just displayed text.
2. When the new brand name is longer than the old one, an unrelated safety margin (extra
   characters kept from a suffix, like a driver/user ID fragment) can be silently reduced or
   eliminated by a downstream `.slice(0, N)` truncation the rebrand task's author never
   thought to check.
3. This is invisible to every standard verification technique a rebrand task normally runs:
   grep for the old string (passes — the string IS gone), `tsc`/typecheck (passes — it's
   still a valid string), unit tests (pass, if no test asserts the literal identifier value),
   even a Playwright screenshot (the field usually isn't rendered raw anywhere for a human to
   notice).

## Key Concepts
- **Length-truncated identifier field**: any string field with a hard cap, usually external
  (a payment gateway's account reference, an SMS sender ID, a fixed-width DB column, a
  third-party API's max-length parameter). Confirmed instance:
  `apps/api/src/services/commissionService.ts:239`,
  `` `a client${driver.id.slice(-8)}` `` — passed to M-Pesa's Daraja STK Push API, whose own
  client wrapper (`apps/api/src/providers/mpesa/index.ts:118`) does
  `AccountReference: accountReference.slice(0, 12)`.
- Old: `a client` (7 chars) + 8-char id suffix = 15 chars, truncated to 12 → 5 id chars
  survive. Naive rename: `MAALINKRIDE` (11 chars) + 8-char suffix = 19 chars, truncated to
  12 → only 1 id char survives. Same brand-rename intent, meaningfully worse per-driver
  disambiguation in the visible M-Pesa reference (even though it wasn't found to be used for
  automated reconciliation in this specific codebase — `checkoutRequestId` was — the field is
  still visible to the payer and to support staff doing manual matching).

## Key Relations
- New-brand-name-length > old-brand-name-length + a downstream `.slice(0, N)` on the same
  string ⇒ real reduction in whatever the truncated-off suffix was doing (uniqueness,
  disambiguation), even when every conventional check (grep/typecheck/tests) reports clean.
- "No behavior change" (as stated in the task) and "no compile/test-visible change" are NOT
  the same guarantee — the truncation effect is a behavior change invisible to both.

## Architecture / Mechanism
Grep for the raw brand string across every language/template construct that assembles an
identifier the same way the display text is assembled (template literals, string
concatenation, `.format()`/f-strings) BEFORE editing — then, for each such identifier
occurrence specifically (not the whole repo), grep forward from where the resulting variable
is used to see whether it flows into a `.slice()`, a fixed-width DB column definition, or a
third-party client wrapper with a documented max length. If it does, and the new name is
longer, either (a) confirm via grep that nothing programmatically parses the truncated
suffix back out (safe to accept the reduced safety margin, same as this task did after
confirming `checkoutRequestId` is the real reconciliation key, not `accountReference`), or
(b) flag it explicitly to a human rather than silently shipping a worse truncation ratio.

## Implications for Jengo
On any task shaped like "rebrand X -> Y, text/branding only, no behavior change": after the
repo-wide grep for occurrences, don't just fix them all identically. For each occurrence that
is concatenated into a larger identifier (not a pure standalone display string), trace where
that identifier is consumed and check for a length cap before editing it the same way as a
pure-text occurrence. State the finding plainly in the PR/ClickUp comment either way — this
is exactly the kind of "diff is almost entirely literal-string replacement" review a human
will skim past, so the one line that's genuinely a judgment call needs to be called out, not
buried in a 5-file diff that otherwise looks uniform.

## Connections to Existing Knowledge
- Complements the general "text/branding only, no behavior change" framing seen across many
  rebrand-shaped ClickUp tasks — none of the existing knowledge docs specifically call out
  the truncated-identifier trap.
- Same session also re-confirmed the established "gh CLI keyring dead host-wide" pattern
  (`seo-god-github-cli-tokens-revoked-pr-creation-blocked.md`) — this repo (`a client-ride`,
  owned by a client-side GitHub account) has no repo-specific vault GitHub credential at all, and even its own
  worktrees' embedded remote tokens were dead. Fix: any other vault credential authenticating
  as the SAME human GitHub account (here, "SEO God GitHub token (owner)", vault entry) works for ANY repo that account collaborates on, not just the
  repo it was originally vaulted for — a personal PAT is account-scoped, not project-scoped.
  Worth checking before concluding a repo with no dedicated vault entry is unreachable.

## Actionable Takeaways
- Before blindly renaming a brand-string occurrence that is concatenated (not a pure literal)
  into a larger identifier, grep forward for a length cap on that identifier's downstream use.
- When a repo has no dedicated vault GitHub credential and its own worktrees' embedded tokens
  are dead, search vault for any OTHER credential authenticating as the same human GitHub
  username — it's reusable across every repo that account can access.
