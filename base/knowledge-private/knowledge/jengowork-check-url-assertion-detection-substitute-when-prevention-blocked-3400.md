---
title: JengoWork check_url/check_assertion is a zero-code recurrence detector - use it when the durable prevention step is permission-blocked
source: JengoWork task 3400 (a client project.com robots.txt cached bot-challenge), TODO dispatch 2026-09-24
type: pattern
date_integrated: 2026-09-24
tags: [jengowork, taskmanager, check_url, cloudflare, a client project, score-gate, needs-input]
relevance_to_jengo: gives a concrete agent-doable action for "incident fixed live, prevention needs a human/permission" tasks, and records that a human moving needs-input -> refined -> todo without a comment does NOT change a blocked capability
---

# check_url / check_assertion as the agent-doable half of a blocked prevention fix

## Core Claims
1. A JengoWork task can carry `check_url` + `check_assertion` (V2 API: send both in `PUT /api/v2/task/{id}`,
   ASCII only). `TaskCheckService.RunAsync` does a plain GET of `check_url` and passes iff the response BODY
   contains `check_assertion` (ordinal, case-sensitive). It does not look at headers or status codes.
2. `TaskCheckBackgroundService` re-runs it hourly, but ONLY for tasks sitting in a testing- or review-kind lane.
   A failure there increments `regression_count`, posts a comment and moves the task back to `todo`
   (first two regressions); at the third it stays put and is flagged for mandatory human review. A network error
   never counts as a regression.
3. On-demand run: `POST /api/items/{id}/check` (native route, numeric item id == task id). It needs a body:
   `curl -X POST -d '{}'`; without one IIS answers `HTTP 411 Length Required`. Success body:
   `{"outcome":"Passed","detail":null,"regressionCount":0}`.
4. For a TODO dispatch the move to `testing` returns 422 `{"gate":"review_confidence","missing":["review_confidence"]}`.
   review_confidence belongs to the reviewer stage, so do not invent it; fall back to `review` (the sweep runs in the
   review lane too) and let the review dispatch supply it.

## Task 3400 facts (Cloudflare, a client project.com)
- 2026-09-24: `POST /zones/{id}/pagerules` with the Cloudflare token still returns 9109; `GET /rulesets` still 10000. the owner had moved
  the task needs input -> refined (09-20) -> todo (09-23) with NO comment and no capability change. Only two Cloudflare
  credentials exist in the vault (one all-zones, one purge-only). A human status move is not an A/B answer.
- Live cache evidence: homepage HTML and robots.txt return `cf-cache-status: HIT` with no origin Cache-Control, while
  wp-login.php and 404s return BYPASS because the origin sends `no-store`. That pattern implies a Cache-Everything-style
  Cache Rule exists in Rulesets (invisible to the token) that still respects origin no-store. Free plan.
- The origin (shared host, Apache behind HAProxy) answers GPTBot/ClaudeBot/python-requests UAs with an HTTP 403
  "Request forbidden by administrative rules" (HAProxy default body), normal and empty UAs with 200. Cloudflare masks the
  403 by serving a cached 200. The "One moment, please..." page is therefore NOT this origin 403 body.
- Not done on purpose: no origin-side no-store edit (would only help if the bad entry came from origin; the earlier
  stuck entry had its own no-store and was cached anyway), no Brave/CDP dashboard session (none running, and it is
  the owner's logged-in session), no token widening (a trust change that is his call).

## Implications for Jengo
- When a task says "fixed live, durable prevention needs a permission/human step", do the reachable part first:
  set `check_url`/`check_assertion` on the task so a recurrence reopens it automatically, then move to `review`
  (not needs input) with the residual human ask stated in one line and implementation_confidence kept honest (about 40).
- Choose an assertion that the failure page cannot contain and the real page always does (`User-agent:` for robots.txt),
  not a volatile value like a sitemap URL, otherwise an unrelated edit reverts the task.
- Recovery on recurrence is the documented one-URL purge with the Cloudflare token, see
  [[cloudflare-page-rules-write-blocked-purge-still-fixes-stuck-challenge-cache-3400]].

## Connections
- Extends [[cloudflare-page-rules-write-blocked-purge-still-fixes-stuck-challenge-cache-3400]] (same task, earlier session).
- Same board/agent lineage: [[a client project-cloudflare-cached-wp-login-challenge-cache-bust-fixes-1669]].
- Companion memory: cloudflare-api-token-vault (correction #3 added).

## Review round (2026-09-24, same task, REVIEW dispatch, no PR)
- Falsified the claims instead of inheriting them: fetched robots.txt as default/Googlebot/GPTBot/cache-busted (all real
  text/plain), read `GET /zones/{id}/pagerules` (0 rules, so the owner had not created A), and read
  `TaskCheckBackgroundService`/`TaskCheckService` on taskmanager develop: hourly sweep, `LaneKind` Testing OR Review,
  assertion is a body-only ordinal `Contains`, network errors do not count as regressions, failure reopens to the
  in-progress lane and the 3rd failure flags for human review. All three claims in the implementer's comment held.
- Scanned every vault project for Cloudflare credential names: still only the two.
- Verdict shape for a live-state task with a human-only prevention tail: approve the reachable half, move to `testing`
  (not back to needs input, which the owner had already moved the task out of twice without a comment), state the A/B ask
  once, keep review_confidence honest (40). Leaving it in review or testing keeps the hourly detector armed;
  todo/needs input would switch it off.
- Mechanics: the review->testing PUT 422s with `gate: comment` until the SAME actor has posted its own comment, but the
  `review_confidence` in that rejected PUT still persisted. Post the comment first, then send the status PUT.
- Detector blind spot to name in the comment: it runs from one server, so a challenge page cached at a single edge
  location, or for under an hour, can slip past it.
