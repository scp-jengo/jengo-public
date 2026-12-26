---
name: jengo-live-meeting-4093-fix-calls-endpoint-task-already-proved-broken
description: PR #86's public-id resolution calls GET /api/v2/task/{publicId} on the real JengoWork API, which returns the SPA's index.html (not JSON) for a public id - exactly what the task's own description already documented as broken, live-verified during review
metadata:
  type: project
---

Task 4093 ("Active Task: resolve public ids in pasted JengoWork URLs") asked to resolve a
pasted JengoWork public task id (e.g. `lZDkQYQ8Vr`) to its numeric id before storing it,
since the numeric-only `/api/v2/task/:id/comment` route otherwise 404s. The task's own
description already stated, from a 2026-09-24 verification: **"a GET with a public id
returns the web app's HTML"** — i.e. the exact endpoint a naive fix would reach for does
not resolve public ids at all.

PR #86 (same bundled commit as [[jengo-live-meeting-4355-toast-not-persistent-pending-only-proposals-query]]
and [[jengo-live-meeting-3887-heading-translation-mistaken-for-content-language-fix]])
added exactly that naive fix anyway: `server.js`'s `active_task` WS handler calls
`GET ${JENGOWORK_BASE_URL}/api/v2/task/${encodeURIComponent(parsed.id)}` with the public
id, checks `resp.ok`, then does `resp.json().catch(() => null)`.

**Live-verified during this review** (2026-09-30) against the real production API
(`JENGOWORK_BASE_URL` defaults to, and is configured as, `<internal-url>`
— the same host this whole review session runs its own JengoWork API calls against):

```
GET <internal-url>
→ HTTP 200, Content-Type: text/html, body = the SPA's index.html
```

`resp.ok` is `true` (200), so the code proceeds to `resp.json()` — which throws on HTML,
is swallowed by `.catch(() => null)`, and the subsequent
`if (taskData && taskData.id != null)` guard silently fails. `nextTask.id` is **never
updated**. The fix is a complete, permanent no-op: every pasted public-id URL behaves
exactly as before the PR, reproducing the task's own headline bug (comment silently fails
to post) on every single occurrence, forever.

**Root failure**: the implementer never ran the one cheap live check
(`curl .../api/v2/task/<public-id>`) that the task's OWN description had already handed
them the answer to. AC #3 (a unit test with a mocked JengoWork response) was also entirely
unmet — `gh pr diff --name-only` shows zero test files touched by this commit.

## Generalized lesson

When a task's own description already states a specific, dated, previously-verified fact
about an external API's behavior ("Verified on <date>: X returns Y"), treat that as
higher-trust ground truth than the implementer's own new code — if the new code's logic
implies that fact must be false for the fix to work, RE-VERIFY the fact live before
trusting the diff, rather than assuming the implementer already checked it. A reviewer
sitting on live credentials to the exact same API (as in this JengoWork-hosted review
flow) can falsify this in one curl call — cheaper than reading the diff twice.

## Connections

- [[jengo-live-meeting-4355-toast-not-persistent-pending-only-proposals-query]]
- [[jengo-live-meeting-3887-heading-translation-mistaken-for-content-language-fix]]

Third independent, live-verified CHANGES REQUESTED finding on the same 4-task bundled
commit (PR #86) — a strong signal this PR was assembled and self-verified with much less
rigor than its own "all 41 unit tests pass" summary implied. None of the three findings
overlap in code area; each required tracing a different specific claim back to ground
truth (a SQL WHERE clause, an untouched LLM prompt constant, and now a live API response
shape) rather than trusting the diff's own framing.
