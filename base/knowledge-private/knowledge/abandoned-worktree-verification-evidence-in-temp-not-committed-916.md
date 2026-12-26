---
title: Abandoned worktree can hold FULLY VERIFIED work (not just uncommitted diff) — check /c/temp for prior evidence before re-verifying from scratch
source: task 916, 2026-08-29, coachingplatform/Coach OS
type: pattern
date_integrated: 2026-08-29
tags: [worktree-adoption, headless-orchestration, verification-gate, shared-host, session-continuity]
relevance_to_jengo: extends the existing "abandoned worktree with pending diff" family of knowledge with a stronger case — a prior session's live-verification artifacts (server logs, screenshots, playwright scripts) can already exist in /c/temp even though the code was never committed, and reading them first avoids re-doing expensive live testing
---

# Abandoned worktree can hold fully verified work, not just an uncommitted diff

## Core Claims

1. `knowledge/worktree-pending-diff-prior-session.md` (and its siblings on live-concurrent-session
   detection) already document that a worktree matching a task ID can hold a prior session's
   uncommitted implementation. Task 916 shows a stronger, previously-undocumented variant: the prior
   session did not just implement the feature — it ALSO ran full live verification (a real
   `dotnet run` with a real OpenAI key, `curl -N` SSE captures, a Playwright login attempt, a
   screenshot) and left the evidence behind in generically-named `/c/temp/coach<taskId>_*` files,
   then died before committing, pushing, marking the PR ready, or posting a ClickUp comment.
2. This is a step beyond the "ABANDONED-WIP-NO-PR VARIANT" already in the TODO-dispatch prompt (which
   only checks `git status`/`git diff HEAD --stat` for uncommitted code) — that check alone would
   have found the code but missed that verification had ALREADY happened, risking a wasted repeat of
   expensive live-LLM/browser testing from scratch.
3. Detection is cheap: `ls -la /c/temp/ | grep <taskId>` (or equivalent) surfaces every artifact any
   session — this one or a predecessor — has written for this task, with real mtimes proving recency.
   Files worth specifically looking for: `*_backend.log`/`*_backend2.log` (dotnet run output — grep
   for real `HttpClient` request/response lines to a real external API, proving a live call
   succeeded), `*_playwright.py` (what the predecessor was trying to prove and how), `*.png`
   screenshots (what it actually saw — including FAILED attempts, which are still useful: task 916's
   predecessor's own screenshot showed a failed login, which turned out to be caused by the
   `YYS_BASE` dev-proxy bug documented in
   [[coachingplatform-vite-base-path-plus-sapi-audio-verify-917]], not a real app bug — reading it
   saved re-discovering that root cause from scratch).
4. A predecessor's OWN verification evidence is not a substitute for fresh verification in the
   current session (the VERIFICATION GATE still requires the current session's own evidence before
   moving the task to review) — but it is a massive head start: it tells you WHAT to test, HOW the
   predecessor tried to test it, and WHERE it broke, before you spend a single live LLM call finding
   that out yourself.

## Architecture / Mechanism

Timeline reconstructed purely from file mtimes and a `date_updated` field, no direct continuity with
the predecessor session:
- 16:19-16:20 UTC: predecessor allocates worktree, bootstrap commit (`wip(916): plan for...`), opens
  draft PR #23, posts the mandatory "Started: <PR URL>" ClickUp comment.
- 16:20-18:32 UTC (local ≈ 18:20-20:32 CEST): predecessor implements the full feature (backend SSE
  endpoints, frontend progressive rendering + Stop button) — never committed.
- 18:39-18:58 UTC local: predecessor runs a local `dotnet run` (with a real OpenAI key set — the
  backend log shows real `System.Net.Http.HttpClient.llm` request/response lines to
  `api.openai.com`), confirms the stream mechanic works end-to-end at the API level, then attempts a
  Playwright browser check with a fake never-registered test account — fails ("Inloggen lukte even
  niet"), screenshots it, and the session ends there. No further artifacts after ~18:58.
- Current session picks up the task ~30-60 minutes later: `git worktree`/`git status` shows the
  uncommitted diff (per the existing ABANDONED-WIP-NO-PR check), and a routine `ls /c/temp | grep
  916` (done for an unrelated reason — checking why a `python -c "open('/c/temp/x.json')"` call
  failed) surfaced the whole evidence trail above.

Because the predecessor's backend log already proved the live OpenAI streaming call worked
end-to-end (before any of the current session's own testing), the current session could move
straight to designing a MORE THOROUGH verification (progressive-rendering samples, a real Stop-click
via Playwright, a curl-based abort test) instead of spending its first live call just confirming the
mechanic exists at all.

## Implications for Jengo

- When adopting an abandoned worktree (per the existing ABANDONED-WIP-NO-PR VARIANT check), ALWAYS
  also run a quick `/c/temp` sweep for the task ID before starting fresh verification. This is a
  30-second check that can save 10+ minutes of duplicate live-LLM/browser testing, and — as in this
  case — can directly hand you the root cause of a problem you would otherwise have had to
  rediscover yourself (the failed screenshot pointed straight at the base-path bug).
- A FAILED verification attempt left behind by a predecessor is still valuable evidence — don't
  filter the sweep to only "did it succeed" files. The failure mode itself (a screenshot, a stack
  trace in a log) is often the fastest path to understanding an environment-specific gotcha before
  hitting it yourself.
- This reinforces the STALE-/tmp WARNING already in the TODO-dispatch prompt (task-ID-stamped paths,
  never generic filenames) from the opposite angle: that warning exists to prevent READING stale
  cross-task contamination as if it were current; this pattern is about DELIBERATELY reading
  same-task artifacts because they legitimately are current — the two aren't in tension as long as
  the grep is scoped to the exact task ID, which the existing convention already enforces on the
  write side (`_916` suffixes) and this pattern just adds a mandatory read-side check for.

## Connections to Existing Knowledge

- Extends `knowledge/worktree-pending-diff-prior-session.md` and
  `knowledge/live-concurrent-worktree-detection-via-repeated-diff-growth.md` (same worktree-adoption
  family) — this is the case where the abandoned session got further than either of those documents
  (past implementation, into verification) before dying.
- Directly connects to [[coachingplatform-vite-base-path-plus-sapi-audio-verify-917]] — the
  predecessor's failed screenshot in this pattern is what led to that file's correction.
- Complements `knowledge/watchdog-live-implementation-never-posted-to-clickup-869em1mcp.md` (same
  root failure class: real work done, nothing ever reaches ClickUp/GitHub) — that entry is about WHY
  this happens (no incremental comment posted); this entry is about HOW to recover cheaply once it
  has already happened.

## Actionable Takeaways

- Added a "check /c/temp for prior verification evidence" step to how abandoned-worktree adoption is
  approached in practice (not yet promoted to a standalone AGENT_PROMPT.md protocol change — this is
  a single, if strong, occurrence; revisit if it recurs).
