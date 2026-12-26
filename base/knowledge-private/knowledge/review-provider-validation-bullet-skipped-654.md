---
title: A task's own final bullet ("prove the credential actually works") can be skipped even when every earlier bullet on the same list is solidly built and tested
source: JengoWork task 654 (jengo-desktop D5, Credential vault), review session, 2026-08-23
type: pattern
date_integrated: 2026-08-23
tags: [review-protocol, code-review-pattern, jengo-desktop, credentials, secrets, dotnet]
relevance_to_jengo: Third confirmed occurrence, same D-series, same day, of "multi-bullet task, last bullet entirely unwired" — strong enough now to treat as a standing risk for every remaining task in this plan (D6, D7), not just a one-off finding.
---

# Provider-validation bullet ("installed -> authenticated -> working test call") skipped entirely while the storage/migration/metadata bullets were all correctly built

## Core Claims
1. Task 654's description had four explicit bullets: (a) SecretStore on Windows Credential
   `credentialAvailable`/`scope`/`owner` metadata reaches the server, (d) provider validation
   `geinstalleerd -> geauthenticeerd -> werkend (testcall)`, without leaking the key. PR #6
   fully and correctly implemented (a), (b), (c) — clean build, live-verified real-key migration
   round trip per the implementer's own comment — and never touched (d) at all.
2. `credentialAvailable` (used throughout NodeAgentService.cs and Program.cs's
   `/api/secrets/status`) only answers "is a non-empty value present" — the "installed" stage at
   best. Nothing anywhere calls the provider's API to confirm the key actually authenticates
   ("geauthenticeerd") or performs a real functional call ("werkend/testcall"). A repo-wide grep
   for `TestConnection`/`TestCall`/`ValidateProvider`/`werkend`/`testcall`/`Authenticated` across
   every `.cs` file returned zero hits.
3. This is invisible on a fast read of the diff because the shipped 4 files (144-line new
   SecretStore.cs plus 3 call-site wirings) look complete and cohesive — nothing about them reads
   as unfinished from the inside. The gap only surfaces by re-checking the diff against the task's
   OWN bullet list, one bullet at a time, rather than judging "does this look like solid,
   well-built code."

## Architecture / Mechanism
Confirmed sequence (jengo-desktop task 654 / PR #6, "D5: Credential vault"):
1. `SecretStore.cs` (new, 144 lines): `Read`/`Write`/`Delete`/`Resolve`/`MigrateIfPlaintext` via
   `advapi32.dll` `CredReadW`/`CredWriteW`/`CredDeleteW`. No method calls out to a provider API at
   all — by design, this class only ever talks to Windows Credential Manager.
2. `NodeAgentService.cs:172-175` (heartbeat payload) and `Program.cs:218-222`
   (`GET /api/secrets/status`) both build a `credentials`/status object shaped exactly like the
   task's bullet (c) — `credentialAvailable`, `scope: "local"`, `owner: "user"` — but
   `credentialAvailable` is computed as `!string.IsNullOrWhiteSpace(_secrets.Resolve(...))`, i.e.
   "a string is present," never a real provider round trip.
3. Build is clean (0 errors), consistent with the earlier three bullets being genuinely solid —
   this is not a broken PR, it's an incomplete one against its own stated scope.
4. Confirmed real gap, not a diff-only illusion, by grepping every `.cs` file in the checked-out
   PR branch (not just the diff) for validation-shaped terms — zero hits anywhere in the repo,
   not just outside this PR.

## Implications for Jengo
- **This is the THIRD confirmed same-day, same-series occurrence** of "a multi-bullet task's
  final, more abstract/cross-cutting bullet gets skipped while the concrete storage/wiring
  bullets are done well": task 652 (D3, escalation-adjacent gap: captured-but-unforwarded auth
  parameter), task 653 (D4, escalation-flow bullet entirely unwired), task 654 (D5, provider-
  validation bullet entirely unwired). All three are in the SAME 7-task plan
  (`jengo-knowledge-private/plans/2026-08-23-jengo-desktop-self-configuring-node-plan.md`), same
  implementer working session, same day.
- **Standing risk for D6/D7 (tasks 655/656), not just a closed finding**: when those come up for
  review, re-run this exact check — read the task's own bullet list one item at a time against
  the diff, especially the LAST bullet, before trusting that a clean build + a live-verified
  "happy path" comment means the task is actually done.
- **The general review-protocol checks already partially cover this** (BULLET-TAG-VS-FULL-SPEC
  CHECK, PATTERN-CONSISTENCY-VS-EXPLICIT-NEW-AC CHECK) but neither is phrased around "the last
  bullet in a numbered list is the one most likely to be dropped" — worth naming explicitly since
  it's now a 3-for-3 pattern in one series, not a general worry.

## Connections to Existing Knowledge
- [[review-escalation-flow-bullet-unwired-cross-check-sibling-task-653]] — same shape (last
  bullet of a multi-bullet task skipped entirely), same D-series, same day. That doc's "read a
  LATER sibling task forward" technique doesn't directly transfer here (D6/D7's own descriptions
  don't explicitly depend on D5's provider-validation output the way D7 depended on D4's
  escalation path) — this finding stands on the task's own explicit AC text alone.
- [[client-captured-auth-parameter-never-forwarded-652]] — same series, same day, different
  specific shape (parameter dropped inside a method vs. a whole bullet never touched).
- `jengo-registry-machine/pr-dependencies.md` — the D1→D2→D3→D4→D5 stacked-PR chain entry now
  needs D3/D4/D5 all marked CHANGES REQUESTED / unmerged, not just D1/D2 MERGED.

## Actionable Takeaways
- When reviewing D6 (task 655) or D7 (task 656), explicitly checklist every bullet in the task's
  own description against the diff before forming a verdict — don't stop once the code "looks
  solid."
- Fix shape for 654 itself: add a `SecretStore` (or `NodeAgentService`) method that performs a
  real, minimal authenticated test call per provider (e.g. OpenAI `GET /v1/models` with the
  resolved key) and exposes only a boolean/status result through `/api/secrets/status` and the
  heartbeat payload — never the key itself. Posted as the CHANGES REQUESTED verdict on task 654.
