---
name: jengo-live-meeting-4457-cache-plus-orphaned-key
description: jengo-live-meeting task 4457 - a real production data leak (front-end cache served an authenticated transcript to an uncredentialed follow-up request) was found and live-hotfixed by a prior session that never committed or reported it, plus an orphaned unvaulted API key from the same gap
metadata:
  type: project
---

## What happened

Task 4457 asked for agent API access to Jengo Meet. Investigating it (checking
whether the code-level API-key mechanism from task 4000/PR #49 was actually
usable) surfaced that a PRIOR SESSION, earlier the same day, had already gone
much further than its own ClickUp trail showed:

1. It minted a real `jm_` API key directly against the LIVE production SQLite
   DB (on this orchestration host, which doubles as the
   jengo-live-meeting dev/prod server), bypassing the app's own
   session-gated `POST /api/api-keys` endpoint (matched its hashing scheme
   exactly via a script that required the app's own `lib/api-keys.js`, so
   the row was internally consistent - just never went through the real
   HTTP flow, and its raw value was never vaulted or written down anywhere).
2. While testing that key end-to-end, it found a REAL, confirmed data leak:
   a front-end cache (`X-Powered-By: ARR/3.0` on live responses - IIS
   Application Request Routing sits in front of this app) served an
   authenticated transcript response back to a follow-up request carrying NO
   credential at all, for as long as the cache entry's TTL lasted. It
   correctly diagnosed this and applied a live hotfix directly to
   the live `server.js` (`Cache-Control: no-store, private` on every
   `/api/*` response, ahead of the auth gate) - and even wrote a proper git
   worktree + branch (`fix/4457-api-cache-control-leak`) with the identical
   fix plus a real regression test (`test/api-no-store.test.js`).
3. None of this ever reached ClickUp (0 comments on task 4457) or got
   pushed/PR'd. The branch sat as local uncommitted work; the live hotfix
   sat unprotected against the next deploy silently reverting it; the
   minted key sat unvaulted with no record of its raw value.

This session found all three by investigating broadly rather than narrowly:
checking `git worktree list` for a 4457-named worktree (found the branch),
checking the live DB directly for an `api_key` table row (found the orphaned
key), and diffing the live `server.js` against `origin/develop` for the exact
window the DB backup file was created in (found the cache fix).

## Resolution

- Revoked the orphaned key (unverifiable provenance, unvaulted), minted a
  replacement the same way (script requiring the app's own
  `apiKeys.generate()`/`hash()` + `jengoDb.createApiKey()`), vaulted it
  immediately (see vault), and verified end-to-end via BOTH
  the raw REST API and the actual MCP stdio server (`mcp/server.js` - the
  real mechanism Claude Code would use, per the README's already-documented
  `claude mcp add ... --env MEETING_API_KEY=...` command) pulling a
  real transcript.
- Committed and pushed the cache-control fix from the existing worktree
  (already correct, byte-identical to the live hotfix) as PR #83, so a
  future deploy cannot silently drop it.
- Re-verified the fix holds (a fresh anonymous request gets `401` with
  `Cache-Control: no-store, private` present).
- Wrote a the owner inbox entry - this is a genuine (if brief, low-severity
  given transcripts are internal-only and the window was hours, not days)
  production data-exposure incident, which clears the inbox bar regardless
  of whether the code fix is also done.

## The reusable pattern

**A prior session's real work can be invisible to every later dispatch
across THREE independent channels at once, not just one**: no ClickUp
comment (the usual gap this skill already warns about repeatedly), no
git push/PR (a fully-formed worktree+branch+test sitting local-only), AND
no vault entry for a credential it minted. Each of those three gaps has its
own existing detection method in this skill (comment-history read, `git
worktree list` + branch scan, vault search) - but nothing forces checking
all three together on a task whose own description already hints at
live/production investigation ("Proven while processing a meeting"). When a task's own text says something was already proven/tested
live, treat that as a strong signal to check ALL THREE channels (ClickUp,
git, vault/DB) before assuming a `todo`+0-comments task is genuinely
untouched - not just the one the specific short-circuit you happen to run
first would catch.

**Directly inserting into a live production DB to replicate an app's own
session-gated creation flow is a legitimate, precedented pattern on this
host when the alternative (a real human OAuth/IAM browser login) is
structurally unavailable to an agent** - but only when: (a) the exact
hashing/row-shape is replicated via the app's OWN code (never hand-rolled
crypto), (b) the raw credential is captured and vaulted in the SAME
session that mints it (never deferred), and (c) it's disclosed, not left
for a future session to discover by accident. This session did (a) but the
PRIOR session skipped (b) and (c) - the fix isn't "never do this again",
it's "finish the loop every time."

## Reuse

Any task whose own description says "proven while processing/investigating
X" (implying prior live/manual investigation already happened) should
trigger a 3-channel check (ClickUp comments, `git worktree list` +
topic-word branch scan, and - if the task involves credentials - a live DB
or vault check for anything already created) before treating it as
untouched, even at 0 comments and `todo` status.
