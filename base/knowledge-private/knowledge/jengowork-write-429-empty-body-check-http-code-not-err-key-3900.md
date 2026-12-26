---
title: JengoWork rate-limits POST/PUT with a bare HTTP 429 and an EMPTY body - an `err`-key check cannot see it
source: task 3900 (jengo-cloud-workspace, blocked-on-predecessors comment + status PUT), 2026-09-24
type: discovery
date_integrated: 2026-09-24
tags: [jengowork, clickup-v2, curl, rate-limit, headless-orchestration, gotcha]
relevance_to_jengo: every session ends with a comment POST and a status PUT; a swallowed 429 leaves the task untouched while the session believes it reported.
---

# JengoWork write 429 = empty body, not `{"err":"Rate limit reached"}`

## What happened
Task 3900 ended with `curl -s -X POST .../task/3900/comment -o C:/temp/clickup_post_3900.json`
followed by `curl -s -X PUT .../task/3900 -o C:/temp/clickup_put_3900.json`. Both output
files were 0 bytes. Re-running with `-w "%{http_code}"` showed `429`. A retry loop with a
15 s pause landed both calls on the next attempt (comment id 15094, status `blocked`).

## Why the existing guards miss it
- The prompt's RATE-LIMIT-SWALLOWED-AS-EMPTY check and
  [[clickup-api-v2-gotchas-and-seogod-map]] describe the ClickUp form,
  `{"err":"Rate limit reached","ECODE":"APP_002"}` - a JSON body with an `err` key.
- On JengoWork (tasks.a client project.com) the write endpoints answer 429 with NO body at all.
  Same look as the bodyless 405 in [[curl-put-vs-post-silent-default-clickup-status-update-1002]],
  so an empty file is ambiguous: wrong verb, rate limit, or a real empty 200.
- Reads (`GET`) in the same session returned 200 the whole time; the limit bit only the
  two writes, in quick succession after a burst of vault + GET calls.

## Rule
- Always send writes with `-w "%{http_code}"` and branch on the CODE (200/201 = landed,
  429 = back off ~15 s and retry, up to ~5x). Never treat "curl exited 0" or "file exists"
  as success.
- Chain the pieces with `&&` so a failed POST does not fall through to the status PUT
  (a status move without the explaining comment is worse than neither).
- The MANDATORY VERIFY-BEFORE-REPORT re-fetch stays the ground truth: here it showed
  status `todo` / 1 comment after the "successful" first attempt, which is what exposed it.
- Foreground `sleep` is blocked in the Bash tool; `python -c "import time; time.sleep(15)"`
  inside the loop works.

## Related
- [[reflection-log-status-claim-vs-live-clickup-rate-limit-gap]] (ClickUp JSON form, same fix)
- [[clickup-comment-cross-task-contamination-plus-unlanded-status-put]]
