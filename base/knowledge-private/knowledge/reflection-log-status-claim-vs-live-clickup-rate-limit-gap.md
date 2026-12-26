---
title: A reflection-log "reconciled to X" claim can be aspirational, not actual — ClickUp write calls silently rate-limit
source: task 869efqna8 ([PoG Vaarkaart] Show published PoG businesses from WordPress on the map), 2026-08-08 follow-up review pass
type: pattern
date_integrated: 2026-08-08
tags: [clickup, rate-limit, reflection-log, verdict-never-actuated, orchestration]
relevance_to_jengo: extends the "verdict never actuated" family with a concrete root cause — API rate-limiting on the shared ClickUp key, not just a skipped step
---

# A reflection-log "reconciled to X" claim can be aspirational, not actual — ClickUp write calls silently rate-limit

## Core Claims

1. This session's own reflection log (written by an earlier same-day pass on this task) stated "Reconciled ClickUp to testing with one comment; no new PR needed" — but the task's LIVE status, fetched fresh at the start of this session, was still `review`.
2. Root cause, reproduced live: this orchestration host's shared ClickUp API key (used by every concurrent session) hits `{"err":"Rate limit reached","ECODE":"APP_002"}` on ordinary GET/POST/PUT calls, apparently under concurrent load from sibling sessions — this session hit it on a plain task GET before doing anything else, then again on the comment POST and the status PUT.
3. A `curl` call to `PUT /api/v2/task/<id>` that gets rate-limited returns HTTP 200-shaped-looking JSON (`{"err":...}`) rather than a network failure — a script or session that doesn't check the response body for an `err` key will believe the write succeeded and log it as fact.

## Key Concepts

- **Aspirational reflection-log entry**: a reflection log line documents *intent carried out this session*, written by the same process that (it believes) just executed the action. If the actual API call silently failed, the log entry is now a false record of history, not a cache of a real action — and it looks identical to a true one to any later reader.
- **Shared-credential rate limit**: unlike per-user API keys, this vault-issued ClickUp key is shared across every concurrent orchestration session on the host. Rate-limit pressure is a function of total concurrent session count, not this session's own call volume — a session making its very first API call of the whole run can still get rate-limited immediately.

## Key Relations

- The existing orchestration prompt's "GENERALIZED VERDICT NEVER ACTUATED CHECK" already tells agents to re-verify live state before trusting a prior comment's stated status transition — this incident shows the same divergence can originate from **internal** record-keeping (this system's own reflection log), not just an external ClickUp comment thread. Both need the same discipline: live status is truth, any log/comment claiming a transition is a claim to verify.
- `knowledge/satellite-repo-not-in-board-mapping-already-shipped-work.md` (same task, same day) documents the substantive discovery (real repo, real merged PR, real verification). This doc is the narrower operational follow-up: the verification was real, but its intended ClickUp side-effect didn't land, and the reason was infrastructure (rate limit), not a mistaken diagnosis.

## Architecture / Mechanism

Reproduced this session:
1. First API call of the session (`GET /task/869efqna8` via PowerShell `Invoke-RestMethod`) → `{"err":"Rate limit reached","ECODE":"APP_002"}`.
2. Switched to `curl` (Bash) — same key, succeeded on retry after a few seconds.
3. Later in the same session, `POST .../comment` and `PUT .../task/<id>` (status change) both hit the same rate-limit error on first attempt, succeeded on retry after 15-25s backoff.
4. Given the same host runs many concurrent orchestration sessions against the same key, a session that does NOT check the response body of a write call (just fires-and-forgets, or `curl -s -o /dev/null`) has no way to detect this — the call "completes" (no shell error, no non-zero curl exit code on a well-formed error JSON body), so a downstream reflection-log write reporting success is not lying, it's just wrong.

## Implications for Jengo

- **Every ClickUp write call (POST comment, PUT status) must be checked for an `"err"` key in the response body before the calling code/reflection-log logs it as done.** A non-2xx-looking JSON body with `err`/`ECODE` is ClickUp's rate-limit shape specifically — ordinary success responses either echo the object or are empty; ordinary auth/permission failures use a different shape (`"err":"...","ECODE":"OAUTH_..."` etc.) but the check is the same: always inspect for `err` before trusting a write.
- **A retry-with-backoff loop (15-25s) is sufficient to clear this rate limit** — it is not a hard/sustained block, just short-window contention. `Monitor` with an `until`-loop retrying every ~15s is the right tool for this on the orchestration host (used successfully this session), rather than a single blind `sleep` + retry.
- When picking up a review/watchdog task whose own reflection log or prior comment claims a status change "was made," treat that specific claim with the same skepticism as an external comment's claim — verify live state before deciding no further action is needed.

## Connections to Existing Knowledge

- Extends [[orchestrator-review-status-reque-loop.md]]'s "verdict never actuated" pattern (there: a prior session's stated intent in a ClickUp *comment* didn't match live status) with a second source of the same divergence: the agent's own internal reflection log, and a concrete root cause (shared-key rate limiting) rather than a skipped/forgotten step.
- Companion to [[satellite-repo-not-in-board-mapping-already-shipped-work.md]] — same task, same day; that doc covers the discovery-and-verification substance, this one covers why the resulting status change didn't take effect the first time.

## Actionable Takeaways

- When a session's own (or a prior session's) reflection log states a ClickUp status change "was made," re-fetch live status before treating that as settled — don't just trust internal record-keeping over the external system of record.
- Wrap ClickUp write calls in a check-response-for-`err` + retry-with-backoff (Monitor until-loop, ~15s interval) pattern on this host, given the shared-key rate limit is a recurring, expected condition rather than an edge case.
