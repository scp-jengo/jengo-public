---
title: jengo-cloud-workspace — resumeSessionId dedup check misses the recoverable state the SAME PR introduces
source: JengoWork task 3229 (AI Session Manager scriptable CLI), PR #25, <github-org>/jengo-cloud-workspace, review session, 2026-09-11
type: pattern
date_integrated: 2026-09-11
tags: [review-checklist, idempotency, dedup, state-machine, jengo-cloud-workspace, session-manager]
relevance_to_jengo: reusable review check — any resource-registry/session-manager PR that both
  adds a new lifecycle state AND ships a dedup/"already exists" guard is at risk of the guard
  only covering the OLD state set, since it was very likely written (or last touched) before the
  new state existed in the same diff.
---

# resumeSessionId dedup check misses the `recoverable` state the same PR introduces

## Core Claim

`jengo-cloud-workspace` PR #25 (tasks #3227/#3228/#3229 — AI Session Manager: provider
detection, registry enrichment, reboot-recovery, scriptable CLI) ships two features in one
diff that interact badly: (1) a new `recoverable` session state (a session whose host process
died — typically a machine reboot — but whose underlying `claude --resume <uuid>`-able
provider session is known to still exist, kept in `termSessions` with `exited: -1,
recoverable: true` instead of being cleaned up), and (2) a `resumeSessionId`-based
"attach an existing provider session as a new portal session" API
(`POST /api/sessions {resumeSessionId: "<uuid>"}`, exposed directly as the CLI's
`session start --provider claude --resume <uuid>` flag — the task's own headline deliverable).

The dedup/"already attached" guard for (2), `portal/server.js:680`:
```js
const already = [...termSessions.values()].find((s) => s.providerSessionId === b.resumeSessionId && s.exited === null);
if (already) return sendJson(res, 409, { error: "provider session is already attached", sessionId: already.id });
```
only matches `exited === null` (a genuinely live session). A `recoverable` registration has
`exited: -1` (set at `server.js:466-468`, the reboot-detection branch of `reattachSessions()`),
so it never matches. Calling `session start --resume <uuid>` for a uuid that already has a
`recoverable` registration therefore does NOT 409 — it spawns a second, independent
`claude --resume <uuid> --remote-control` host process and creates a brand-new session entry,
while the stale `recoverable` entry stays in the list untouched (nothing ever reaps it). If
that stale entry is later clicked "Recover" in the portal UI (or resumed via
`POST /sessions/{id}/resume`), a THIRD, independent process attaches to the SAME underlying
Claude session concurrently with the live one from step 2 — real risk of the user's own
session transcript file getting corrupted by two concurrent writers, or the mobile Claude app
showing conflicting/duplicate state for what the user believes is one conversation.

## Why this specific bug shape recurs

The dedup check was very likely written (or last touched) with only the pre-existing state set
in mind (`alive` vs `exited-and-cleaned-up`) — `recoverable` is a NEW third state this exact PR
adds. Nothing forces a dedup guard's predicate to be re-derived from the full current state
enum; it silently keeps checking against the OLD enum. This is a same-PR variant of two already-
documented but distinct checklist items:
- **STATE-ENABLING CHECK** (in the standing review protocol) covers a PRE-EXISTING, untouched
  file becoming unsafe once a NEW state becomes reachable for the first time.
- **IDEMPOTENCY-GATE-KEYED-TO-RECORD-NOT-ACTION-SUCCESS** covers a dedup gate keyed to the
  wrong signal (record-exists vs action-succeeded).

This case is neither: the vulnerable predicate and the new state are introduced in the SAME
diff, by the SAME author, in service of two features that are individually well-designed and
individually well-tested (63/63 tests pass, including dedicated injection-defense tests for the
`resumeSessionId` UUID validation) — the gap is purely in the interaction between them, and
the PR's own test suite never constructs a `recoverable` entry and then exercises the
dedup-attach path against it (it tests reboot-recovery via `/resume` on the SAME id, and
dedup-attach via `POST /sessions` against a LIVE session, but never the cross-product).

## Detection heuristic for future reviews

Whenever a diff (a) adds a new value to an existing state enum/set (a new status, a new flag
combination that changes what "already exists"/"already active" means) AND (b) the same diff
or a nearby pre-existing check has a dedup/uniqueness/"already attached" guard over sessions of
that same resource type: enumerate every state the guard's predicate currently matches
(`exited === null`, `status === 'pending'`, etc.) against the FULL new state set the diff
introduces, not just the states the guard's own author was thinking about when they wrote it
originally. A guard that reads as obviously correct in isolation (it correctly rejects an
attempt to double-attach a LIVE session) can still be incomplete relative to a state the SAME
commit just added a few dozen lines away.

## Fix Direction

Extend the predicate to cover every state that represents "this provider session already has a
portal registration a caller could act on instead of creating a duplicate":
```js
const already = [...termSessions.values()].find((s) => s.providerSessionId === b.resumeSessionId && (s.exited === null || s.recoverable));
```
and point the 409 error at the existing entry's id so callers use `POST /sessions/{id}/resume`
on it (which correctly respawns/reattaches) rather than creating a second, competing
registration.

## Connections to Existing Knowledge

- [[jengo-cloud-workspace-foundation-pr-and-manual-deploy-1157]] — same repo, PR-stacking and
  base-branch conventions.
- [[windows-cmdexe-argv-injection-via-node-pty-2990]] — same repo, same `adapters.buildSpec`
  function this PR extends for `resumeSessionId`; confirmed this PR's UUID validation
  (anchored `^[0-9a-f]{8}-...{12}$/i` regex, checked at both the API layer and in `buildSpec`
  as defense-in-depth) correctly closes off the injection class that memo documents — the
  finding in THIS doc is a pure correctness/data-integrity bug, unrelated to injection.

## Review Outcome

CHANGES REQUESTED on PR #25 (task 3229) with this one file:line finding; everything else in
the PR (existence-only auth detection, native session discovery, registry field enrichment,
autostart gating, CLI/wrappers) independently verified correct against the task's Done-when —
fresh worktree, `npm test` 63/63 passing, full read of `adapters.js`/`providers.js`/`server.js`.
