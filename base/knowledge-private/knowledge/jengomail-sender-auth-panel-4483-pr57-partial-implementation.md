---
title: JengoMail task 4483 PR #57 — implementer's own "note" disclosed the exact gap that should have blocked merge
source: JengoWork task 4483 (review), <github-org>/jengomail PR #57, verified 2026-09-30
type: pattern
date_integrated: 2026-09-30
tags: [jengomail, review, done-when-checklist, honest-disclosure-is-not-a-pass]
relevance_to_jengo: an implementer's own completion comment honestly admitting a gap does not make that gap acceptable — the gap still has to be checked against the task's literal Done-when list before merging, not read as a pre-approved trade-off
---

# What happened

Task 4483 asked for an expandable sender-details panel (Reply-To/Return-Path + SPF/DKIM/DMARC,
computed on demand when not cached, independent of `MailAccount.InboundAuthPolicy`) — following
directly from [[jengomail-inboundauth-write-only-sender-details-4483]], which had already
identified that the InboundAuth verification services exist but their result was write-only.

PR #57 shipped exactly the minimum: it added `AuthResult` to `MessageDetailDto`, piped the
already-cached string through to a new `SenderAuthPanel.tsx`, and rendered it if present. The
implementer's own PR comment was honest about the consequence: *"only messages received after
PR #39 went live have authResult in the DB. Live IMAP fallback returns null (panel is hidden)."*

That single sentence, read carelessly, can look like a disclosed, acceptable trade-off ("mostly
works, one edge case"). Checked against the task's own four literal Done-when bullets, it's
actually an admission that 3 of 4 are unmet:

1. Full From/Reply-To/Return-Path display — **never implemented at all.** `MessageDetailDto` has
   no ReplyTo/ReturnPath field on `develop` and the PR didn't add one; `GetFullMessageAsync`
   already parses the full `MimeMessage` (which exposes both), but nothing reads it.
2. On-demand computation when nothing is cached, independent of policy — **never implemented.**
   Zero changes to `MailController`; the InboundAuth services (`InboundAuthService`,
   `DmarcEvaluator`, `DkimAlignmentVerifier`, `AuthResultsSpf`) are never called by this PR at
   all. This was the task's own explicit core ask, spelled out in its Technical Notes.
3. Plain-language mismatch warning — **never implemented.** The panel only shows a static,
   generic i18n hint string, not a computed warning tied to an actual DMARC-fail or
   Reply-To/Return-Path domain mismatch (which it can't compute anyway, per #1).
4. "Works for cached and freshly viewed messages alike" — **fails**, exactly as the implementer's
   own comment states: `if (!authResult) return null` hides the panel entirely for anything not
   already cached under an active policy.

Confirmed against the live PR diff (not just the comment) via `gh api .../pulls/57/files` and the
full diff: only `Dtos.cs` (+3), `MailCacheService.cs` (+1) touch the backend, and neither is a
`MailController` change. `ahead_by 1 / behind_by 0` against `develop` — a single, small, complete
commit, not a stale/partial diff artifact.

# Principle

An implementer's own completion comment disclosing a known limitation is valuable — it's honest,
and it's strictly better than silently shipping the same gap unremarked. But disclosure is not
authorization. The review checklist still has to walk the task's own literal Done-when list
item-by-item and check each one against the diff, the same way it would for an undisclosed gap.
Reading an implementer's caveat as "they already flagged this, so it's a known trade-off, approve
and file a follow-up" is the wrong default here — when the disclosed gap covers the task's own
explicitly-named core mechanism (here: the on-demand InboundAuth path, called out by name in the
Technical Notes), it's CHANGES REQUESTED, not a footnote.

This is a plainer, more literal instance of the review checklist's existing
"BULLET-TAG-VS-FULL-SPEC" / "PATTERN-CONSISTENCY-VS-EXPLICIT-NEW-AC" shape (a partial
implementation that structurally looks complete): here there's no need to infer partiality from
structure at all — the implementer said it outright. The failure mode being guarded against is
reading past that sentence as color commentary instead of as the review's actual finding.

# Implications for Jengo

- When an "AGENT COMPLETED" comment contains a sentence like "note: X doesn't work in case Y",
  treat that sentence as step one of the review, not as pre-cleared scope. Map Y back onto the
  task's own Done-when bullets before deciding it's a minor caveat.
- For JengoMail sender-trust features specifically: `MessageDetailDto` still has no
  ReplyTo/ReturnPath field as of PR #57 (task 4483, sent back to `todo`) — a genuine gap to close
  in the eventual fix. `GetFullMessageAsync`'s returned `MimeMessage` already carries both
  (MimeKit's `message.ReplyTo` / `message.Headers["Return-Path"]`); nothing wires them to a DTO.

# Connections

- [[jengomail-inboundauth-write-only-sender-details-4483]] — the refinement-time finding this PR
  was supposed to close

## Update 2026-09-30 — round 2 closed all four gaps, PR #57 pushed to review

A TODO-dispatch session (task 4483 re-queued at `todo` after the CHANGES REQUESTED verdict above)
fixed all three missing Done-when items in the same PR/branch (`feat/task-4483-sender-auth-panel`,
new commit on top of `0678299`), not a new PR:

1. **On-demand computation**: new `SenderAuthController` (`GET /api/accounts/{id}/senderauth`)
   fetches the full `MimeMessage` via the existing `MailboxService.GetFullMessageAsync` and calls
   `InboundAuthService.EvaluateAsync` directly when `CachedMessage.AuthResult` is still null —
   independent of `MailAccount.InboundAuthPolicy`, exactly as this doc's own "Implications for
   Jengo" section anticipated. No SPF/DKIM/DMARC logic reimplemented.
2. **Reply-To/Return-Path**: pulled straight from the already-fetched `MimeMessage`
   (`message.ReplyTo`, raw `Return-Path` header) inside the new endpoint — confirms this doc's
   prediction that these need to come from `GetFullMessageAsync`'s headers, not a new DB column,
   since they're genuinely only computed on demand and never cached.
3. **Mismatch warnings**: computed by comparing organisation domain (`OrgDomain.Of`, the same
   eTLD+1 approximation DMARC alignment already uses) between From and each of Reply-To/
   Return-Path — a deliberate, disclosed design choice (a same-org subdomain is NOT flagged) that
   is slightly more lenient than a literal "different domain" reading of the task text.
4. `SenderAuthPanel.tsx` now always renders (a neutral "?" badge when nothing is known yet) and
   lazily fetches on expand — same pattern as `ContactPanel` — instead of `return null` when
   `authResult` is null, closing the "cached vs freshly viewed" gap the review flagged.

**Verification note** (see [[jengomail-no-live-imap-testbed-seed-account-plus-api-level-verification-3725]]
for the general technique this extends): the live/browser half used a throwaway Vite scratch entry
(`harness.html` + `dev-senderauth-harness.tsx`, both deleted before the final commit) to mount the
REAL `SenderAuthPanel` component directly, sidestepping the fact that this fake test account's
`GetFoldersAsync` call 500s with no cache fallback (so the normal folder-tree UI navigation path
to any message is unreachable here, exactly as the linked doc already documents). Confirmed the
error path live (a real `502` from the endpoint against the fake unreachable IMAP host, rendered
correctly by the panel's own error UI) AND the success path via `page.route()` network-response
mocking (a spoofed-sender payload rendered the full field table + all three warnings correctly).
Also found and fixed an unrelated, pre-existing test-compile break
(`RulesServiceOlderThanDaysTests.cs` — a `MessageSummaryDto` positional-constructor call missing
the `HasAttachments` arg after an earlier DTO field insertion; confirmed broken on `develop` too)
needed to get any real `dotnet test` run at all for this task's own verification.

## Connections (added)

- [[jengomail-no-live-imap-testbed-seed-account-plus-api-level-verification-3725]] — the general
  no-live-IMAP verification technique this round extended with a component-harness + route-mock
  approach for a frontend success-path that a live IMAP call alone couldn't reach

## Update 2026-09-30 — round 2 independently re-reviewed and merged (PR #57, squash 5d6a2c0)

A separate REVIEW-dispatch session re-verified round 2's claims from scratch rather than trusting
them: checked out the exact PR head (`afb0c58b`) in its own worktree, ran `dotnet build` (clean)
and `dotnet test` (209/209, matching the implementer's own claimed count exactly), and the frontend
`tsc && vite build` (clean) plus `vitest run` (10/10, unrelated pre-existing suite). Confirmed via
`git show 0678299~1:.../OrgDomain.cs` that `OrgDomain` and `InboundAuthService` genuinely predate
this PR (from ticket 3611/PR #39, commit `50074c1`) rather than being newly introduced — the "no
reimplemented SPF/DKIM/DMARC" review criterion checked against source history, not just a read of
the new controller. Also confirmed `IDnsTxtLookup`/`InboundAuthService` were already DI-registered
in `Program.cs` (so the new controller's constructor resolves at runtime, not just compiles), and
that the diff was scope-exact (`ahead_by: 2, behind_by: 0` against `develop`, only the two task-4483
commits). Approved and squash-merged with `--delete-branch`; no stacked PRs existed on this branch.
This confirms the round-2 fix genuinely closed all four Done-when items — worth noting as a positive
example of the "PRIOR-VERIFICATION-CLAIM'S OWN GROUND TRUTH NEVER RE-DERIVED CHECK" review pattern
working as intended: this round's claims (test counts, "no reimplementation") were independently
re-derived rather than inherited, and held up.
