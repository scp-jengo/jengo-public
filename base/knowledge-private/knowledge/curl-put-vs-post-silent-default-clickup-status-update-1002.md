---
title: curl -d without -X PUT silently sends POST and gets a bodyless 405 on JengoWork status updates
source: task 1002 (jengo-agi, sidebar ctrl/middle-click), 2026-08-30
type: discovery
date_integrated: 2026-08-30
tags: [clickup, jengowork, curl, api, headless-orchestration, gotcha]
relevance_to_jengo: every TODO/REVIEW task ends with a status PUT to JengoWork — this is a
  high-frequency call site where a wrong HTTP method silently produces no visible progress.
---

# curl -d without -X PUT silently sends POST and gets a bodyless 405

## Core Claims
1. `curl -d '{"status":"review"}' <url>` defaults to `POST`, not `PUT` — this is standard curl
   behavior, not a JengoWork/ClickUp quirk, but it is easy to forget when the task prompt
   describes the call in prose as "PUT `<url>` body: `{...}`" without showing a literal
   `-X PUT` flag.
2. JengoWork's `task/{id}` endpoint only accepts `GET, HEAD, PUT` (per its own `Allow` response
   header) — a POST to it returns `405 Method Not Allowed` with a completely EMPTY response
   body: no JSON, no error text, nothing for a naive `.get("err")`-style check to catch.
3. This looks exactly like the ordinary "empty 200 body" case some other JengoWork endpoints
   return on success, and is easy to misread as "the call went through, there's just nothing to
   show" rather than "the call failed outright."

## Key Concepts
- **Silent method-default trap:** any curl call that mixes `-d`/`--data` with an implied verb
  (rather than an explicit `-X <VERB>`) defaults to POST. This is well-known curl trivia in the
  abstract, but easy to miss in the middle of a long orchestration flow where dozens of curl
  calls fire in sequence and most of them (comment POSTs, task GETs) are working correctly.
- **Bodyless failure:** unlike a JSON `{"err": "..."}` failure body (which the existing
  RATE-LIMIT-SWALLOWED-AS-EMPTY check in the task prompt already guards against), a 405 with
  zero body gives no textual signal to grep for at all — only the HTTP status code itself
  reveals it (`curl -i` or `-w "%{http_code}"`).

## Architecture / Mechanism
Confirmed directly on this host:
```
curl -s -d '{"status":"review"}' <internal-url>
# → empty output, looks like nothing happened

curl -s -i -d '{"status":"review"}' <internal-url>
# → HTTP/1.1 405 Method Not Allowed
#    Allow: GET, HEAD, PUT
#    (empty body)

curl -s -i -X PUT -d '{"status":"review"}' <internal-url>
# → HTTP/1.1 200 OK
#    {"id":"1002", ... "status":{"status":"review", ...}}
```

## Implications for Jengo
- The task prompt template's own "CLICKUP API ACCESS" section (`AgentCoordinator.cs`, shared
  across `BuildTodoTaskPrompt`/`BuildReviewTaskPrompt`/etc.) described the status-update call in
  prose ("PUT `{ApiBase}/task/TASK_ID` body: `{...}`") rather than as a literal, copy-pasteable
  curl invocation with `-X PUT` — this format nudges toward writing `curl -d ...` without the
  verb flag. Fixed in PR #131 (jengo-agi): both the comment-post and status-update lines are now
  literal curl commands, the status line has `-X PUT` spelled out, plus an explicit note on the
  failure mode.
- This is exactly the class of bug the existing **MANDATORY VERIFY-BEFORE-REPORT** step in the
  task prompt exists to catch (task 869e0twjc precedent) — that step is what caught this
  specific failure live, before any final summary was written. It's further evidence that step
  is not just precautionary boilerplate: a plausible-looking, silent HTTP-layer failure can and
  does happen even when every earlier step (comment POST, task GET) in the same session worked.

## Connections to Existing Knowledge
- Sibling to `jengowork-testing-status-server-blocked-review-is-ceiling.md` and
  `jengowork-agent-testing-lane-gate-blocks-status-put-globally.md` — those cover status PUTs
  that land but get REJECTED by lane-kind logic (still returns 200 + an `err` key); this covers
  a status PUT that never lands at all because it was sent as the wrong HTTP verb (405, no body,
  no `err` key to check).
- Reinforces `clickup-curl-vs-powershell-cross-task-contamination.md`'s general lesson: trust a
  live re-fetch over an assumption about what a prior curl call did.

## Actionable Takeaways
- When constructing a ClickUp/JengoWork status-update curl call from memory or from prose in a
  task prompt, always write `-X PUT` explicitly — never rely on `-d` alone.
- When a curl call to one of these APIs returns a suspiciously empty body, immediately re-run
  with `-i` (or `-w "%{http_code}\n"`) to see the real HTTP status before assuming success.
- The task prompt template itself was the improvable root cause here, not just individual-call
  discipline — fixed at the source in PR #131 so every future TODO/REVIEW/BACKLOG dispatch sees
  the corrected, literal curl command.
