# Refinement: verify a task's own stated external blocker live before writing the spec around it (task 3549, jengo-live-meeting)

## What happened

Task 3549 (backlog, jengo-live-meeting) was a well-written spec describing semantic
retrieval for Ask Jengo. Its own description stated: "Blocked on nothing except the
key [OPENAI_API_KEY] ... the local .env does not have [one] (it holds a placeholder
that 401s)."

Before writing the refined spec, the live deployed `.env` (`C:\meeting\.env` on this
dev server — the actual running instance, not the 60-commits-stale local git clone at
`<jengo-root>-live-meeting`) was checked directly, and a live
`openai.embeddings.create()` call was made with the key it holds. It succeeded
(200, 1536-dim vector). The key is real and working — someone had rotated it in
between the task being written and this refinement session (`.env` mtime and
`.env.bak-20260917*` sidecar files show it was touched 2026-09-17, two days before
this session).

Had the blocker been trusted as still-true and copied into the refined spec verbatim,
the natural refinement move would have been `needs input` (external credential
missing) instead of `refined` — costing a full round-trip for a blocker that no
longer existed.

## The generalization

This is the same underlying principle as
[[a client-hero-framing-stale-blocker-claim-live-recheck-869etva9w]] (an infra
blocker cited in a PRIOR COMMENT is a timestamped snapshot, re-test it before
re-escalating) — but it applies one stage earlier than that note covers. That note
is about a review/TODO session re-testing a blocker someone else already tried to
solve. This instance shows the identical trap exists in REFINEMENT, on a blocker
stated in the task's OWN DESCRIPTION, before any implementation session has even
started:

- A task's stated external-resource blocker (API key, credential, service account,
  "waiting on X to be provisioned") is a claim about state at the time the task was
  written, not a durable fact.
- Vault/`.env` state on this org's infrastructure changes independently of ClickUp —
  nothing pushes a "the key now works" update back onto an open task.
- When the check is cheap (grep the live `.env`, make one real API call), do it
  during refinement, before deciding between `refined` and `needs input`. It can
  change which one is correct.
- Where to check: the LIVE deployed instance's config, not a local git checkout —
  this dev server directly hosts several live services (`C:\meeting` for
  jengo-live-meeting) alongside stale local clones of the same repos; only the live
  one reflects what a human/other process actually configured.

## Reuse

Before writing a refined spec that inherits a task's own stated external blocker
into `needs input` or into Technical notes as still-open: spend one cheap live probe
re-testing that specific claim (curl the API, grep the live env file, make one real
call) rather than propagating it unverified. This can turn a would-be
`needs input` round-trip into a same-session `refined`.
