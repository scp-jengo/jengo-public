---
name: ClickUp tmp-file caching across orchestration sessions
description: Bash /tmp/ paths persist across orchestration sessions on this Windows host — a curl-into-tmp pattern can return stale content from a prior task's session, silently producing wrong-comment-count reads that trigger duplicate ClickUp comments
type: feedback
---

# ClickUp tmp-file caching across orchestration sessions

## The failure mode

Observed during task `869d7xu14` re-queue (Step 3 — domain-model migration):

1. `curl ... > /tmp/comments.json` to fetch ClickUp comments.
2. Python loop over `/tmp/comments.json` printed **2 comments**, dated `1778419540247` and `1778424713296`.
3. Honored those as the live state, posted a "corrective-diagnosis" comment.
4. Re-fetched into `C:/temp/comments_after.json` (different path) and got **3 pre-existing comments** — the corrective-diagnosis was already on file (`1778432773604`), making my post a near-verbatim duplicate.
5. The two dates I "saw" in step 2 (`...19540247` and `...24713296`) match the comments on a *different* task (`869d7xu26`) per a recent reflection-log entry.

So `/tmp/comments.json` was **stale** — content from a previous session's task, not the curl I just ran. Either the curl wrote to a different path the bash tool resolved, the curl returned empty/error and the previous file content survived, or the MSYS `/tmp` layer aliases to a shared location that lingers.

The duplicate ClickUp comment was caught and deleted, but only because I happened to re-verify before final integration. With a stricter "trust the local file" path I would have left the duplicate on the audit trail — exactly the duplicate-invocation loop the orchestrator protocol forbids.

## The rule

When fetching ClickUp comments (or any API state) into a local file inside an orchestration loop, do not trust the file contents without proof of freshness.

**Why:** `/tmp/` paths on this Windows bash host are not reliably session-scoped. A prior orchestration session's curl output can survive into the current session and be mistaken for live data. The stale dates look plausible because they are real comment IDs from real tasks.

**How to apply:**
1. Prefer Windows-native paths (`C:/temp/<unique>.json`) over `/tmp/<name>.json` for transient API captures.
2. Include the current task ID in the tmp-file name (e.g. `C:/temp/comments_869d7xu14.json`) so cross-task contamination is obvious on inspection.
3. After fetching, sanity-check the response shape against expected fields before acting — e.g. confirm at least one comment body contains the current PR number or task ID. If neither matches, treat the file as stale and re-curl.
4. If you find yourself about to post "another corrective comment" because the live state seems to be missing one, **re-fetch first** and grep the live response for any phrase from the comment you're about to post. A duplicate-by-stale-cache produces an exact-text match against an existing comment.

## Adjacent rule (already on file, reinforced here)

When a re-queue diagnosis cites a PR number, verify the PR's branch name embeds the current task ID (`gh pr view <N> --json headRefName,title`). Sister-step PRs in a velocity umbrella share the same inherited-debt CI signature, so a misattribution looks internally consistent — only the PR-to-task binding catches it.

## Signal vs. noise

The "prior agent already diagnosed this" reassurance is a *log-presence* signal, not a *truth* signal — and the file-system version of that hazard (a stale tmp file looking like fresh API output) is just as load-bearing. Always reach for the live source when the action you're about to take is durable (ClickUp comment, status change, code commit).
