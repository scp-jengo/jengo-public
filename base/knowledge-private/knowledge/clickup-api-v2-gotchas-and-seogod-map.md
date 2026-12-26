---
title: ClickUp API v2 — gotchas + SEO God workspace map
source: SEO God pSEO Velocity Integration session 2026-05-10
type: pattern
date_integrated: 2026-05-10
tags: [clickup, api, automation, seo-god, integrations]
relevance_to_jengo: ClickUp is the canonical task tracker (no MCP, only direct REST). Two limitations cost a full hour this session. This file documents both the API gotchas and the SEO God workspace IDs for fast, predictable scripted task creation.
---

# ClickUp API v2 — what works, what silently doesn't, and where SEO God lives

## Authentication and base

- **Base:** `https://api.clickup.com/api/v2`
- **Header:** `Authorization: <api-key>` (NOT `Bearer <api-key>` — ClickUp uses the raw key)
- **API key:** read from the agent's own configuration or the vault, never printed. There is **no ClickUp MCP server** — use `curl` or `urllib.request` directly.

## Endpoints I actually use

| Action | Method + path | Notes |
|---|---|---|
| Create task | `POST /list/{list_id}/task` | Body: `{name, description, tags[], status, priority, time_estimate, parent}` |
| Update task | `PUT /task/{task_id}` | Same body keys; partial update |
| Get task | `GET /task/{task_id}` | Add `?include_subtasks=true` for tree |
| Delete task | `DELETE /task/{task_id}` | Permanent (no archive intermediate) |
| Add checklist | `POST /task/{task_id}/checklist` | Body: `{name}`. Returns `{checklist:{id,...}}` |
| Add checklist item | `POST /checklist/{checklist_id}/checklist_item` | Body: `{name, assignee?}` |
| Add dependency | `POST /task/{task_id}/dependency` | Body: `{depends_on: <other_task_id>}`. Sets `task_id` as blocked-by `other_task_id` |
| List spaces / folders / lists | `GET /team/{team_id}/space`, `/space/{id}/folder`, `/folder/{id}/list`, `/space/{id}/list` (folderless) | Crawl top-down to find the right list |

## Units and conventions

- **`time_estimate` is in milliseconds.** 1 work day = 8 h = `28_800_000`. 0.5 d = `14_400_000`. Sending `0.5` (number) sets it to half a millisecond — useless. Always multiply.
- **`priority` orderindex:** 1=urgent, 2=high, 3=normal, 4=low. The PUT/POST accepts the orderindex as integer.
- **`status`** is the literal string of the workflow stage (e.g. `"backlog"`, `"todo"`, `"done"`), not an internal ID.
- **`tags`** is a list of tag-name strings. ClickUp creates tags on the fly if they don't exist on the list.

## Two silent limitations that will burn you again

### 1. `parent: null` does NOT detach a subtask

`PUT /task/{id}` with `{"parent": null}` returns **HTTP 200 OK** but the parent stays unchanged. Same for `{"parent": ""}`. This is undocumented and there is no v2 endpoint that does the conversion. The UI's "Convert subtask to task" right-click menu uses an internal endpoint that is not part of the public API.

**Workaround that works:** recreate the task as a top-level task and delete the original.

```python
# 1. Read the original
old = GET(f"/task/{old_id}")

# 2. Create new top-level (no `parent` in body)
new = POST(f"/list/{list_id}/task", {
    "name": old["name"],
    "description": old["description"],
    "tags": [t["name"] for t in old["tags"]],
    "status": old["status"]["status"],
    "time_estimate": old["time_estimate"],
    "priority": old["priority"]["orderindex"] if old["priority"] else None,
})
new_id = new["id"]

# 3. Copy each checklist + items
for cl in old["checklists"]:
    cl_resp = POST(f"/task/{new_id}/checklist", {"name": cl["name"]})
    cl_id = cl_resp["checklist"]["id"]
    for item in cl["items"]:
        POST(f"/checklist/{cl_id}/checklist_item", {"name": item["name"]})

# 4. Delete the original
DELETE(f"/task/{old_id}")
```

Cost: task IDs change. Anyone who saved a link to an old subtask gets a 404. Update any external references (umbrella description, docs) with the new IDs.

### 2. Board views hide subtasks by default

Newly-created subtasks (with `parent` set) are in the right list, but a board view (`/v/b/li/{list_id}`) does not show them unless the user toggles **Customize → Subtasks → As separate tasks** (or **Expand all**). List view shows them under the parent with a fold icon. This caused a "the tasks aren't there!" alarm this session — they were there, just hidden.

**Decision rule:** if the work items need to be visible in someone's existing board, create them as top-level tasks with dependencies, NOT as subtasks under an umbrella. The umbrella pattern is fine when the user explicitly wants a hierarchical Gantt-style view, but its default visibility loss costs more than it saves.

## SEO God workspace map (frozen 2026-05-10)

Use these IDs in scripts; they don't change. (Verify with `GET /folder/{id}/list` if you suspect drift.)

| Layer | Name | ID |
|---|---|---|
| Workspace (team) | GigsHub Workspace | `9012956001` |
| Space | Team Tasks | `90124247049` |
| Folder | Internal Projects | `90126650982` |
| **List** | **SEO God** | **`901215927087`** |
| Board view URL | — | `https://app.clickup.com/9012956001/v/b/li/901215927087` |

Also useful folders in the same space (Team Tasks):

| Folder | ID |
|---|---|
| Management | `90129599497` |
| Client Projects | `90126651004` |
| Client Websites | `90129599506` |
| Internal Websites | `90129599505` |
| AI Agents | `90129599504` |

### SEO God status workflow

The list overrides the default ClickUp statuses with this 14-state workflow (orderindex-aligned):

```
backlog → needs input → refined → someday → planned →
blocked → todo → busy → feedback → review → testing →
done → obsolete → archive
```

Default for new tasks: `backlog`. After refinement: `todo`. The `refined` stage is real but in practice we skipped it during the pSEO setup — `backlog → todo` was the right call once acceptance criteria were committed.

### SEO God custom fields and tags

- **Custom field on every task:** `Business value (euros)` (currency). Underused — fill in when planning so the list can rank by impact.
- **Tags actually used:** `backend`, `frontend`, `database`, `migrations`, `gsc`, `wordpress`, `wordpress-plugin`, `seo-god`, `bug`, `improvement`, `tech-debt`, `qa-discovered`, `integration-test`, `build-broken`, `cpt`, `css`, `faq`, `gutenberg`, `taxonomy`, `theme-compat`, `keywords`, `title-ab-tester`, `performance`, `plugin`, `technical`, `ux`. No formal taxonomy — these grew organically. When in doubt, prefer existing tags over inventing new.

## Three patterns that paid off in scripts

### A. Always read first, then write

Don't blind-PUT a description over an existing task. Always GET first to preserve content you don't know about (e.g. comments-attached descriptions, third-party additions). Append rather than replace when both are valid.

### B. Treat HTTPError 400 with "already exists" as success

ClickUp returns 400 when you `POST /task/{id}/dependency` with a dependency that already exists. This is not a real error for an idempotent re-run. Catch the 400, parse the body, treat "already" as OK.

### C. JSON encoding is ASCII-safe by default in Python

`json.dumps(body)` defaults to `ensure_ascii=True`, so non-ASCII characters in descriptions become `\uXXXX` escapes in the request bytes — no UTF-8 issues on the wire. The trap is **printing** Unicode to a Windows console (cp1252) — see `windows-python-cp1252-unicode-trap.md`.

## Rate limit

The free / personal-token limit is generous but real (~100 req/min). Sleep 0.3–0.4 s between writes in batch scripts. This session's full migration ran ~150 calls in ~70 s with that pacing and never hit a 429.

**The ~100 req/min budget is shared across every concurrent orchestration session using this token, not per-session (2026-08-03, task 869ecwc06).** A single-task refinement session making only 5-6 sparse GET calls over ~10 minutes — nowhere near the documented threshold on its own — hit `{"err":"Rate limit reached","ECODE":"APP_002"}` repeatedly, twice in a row on individual calls with no batching involved. This orchestration host runs many concurrent Jengo sessions against the same personal API key simultaneously (each working a different ClickUp task), so the rate-limit window is consumed by the whole fleet, not reset per agent. Don't diagnose APP_002 on a low-volume script as a bug in that script's own pacing — it's very likely fleet-wide contention. Fix: on APP_002, back off (~10-15s) and retry in a loop (3-8 attempts is usually enough) rather than assuming the key is invalid or escalating; do not fall back to a different credential store, the key itself is fine. This is a variant of the same shared-host contention family as `shared-tmp-curl-output-race-on-orchestration-host.md`, but for the ClickUp API's own rate limiter rather than local temp-file collisions.

**A rate-limited response looks exactly like a zero-comment task if your verification script defaults on missing keys (2026-08-03, task 869ed4z2m).** During the MANDATORY VERIFY-BEFORE-REPORT re-fetch, `curl` returning `{"err":"Rate limit reached","ECODE":"APP_002"}` has no `"comments"` key at all. A Python snippet like `d.get('comments', [])` silently defaults to `[]` and reports "comment count: 0" — this is indistinguishable from a genuinely stale/empty result unless you explicitly check `if 'err' in d` first. On task 869ed4z2m this produced three consecutive false "0 comments" reads in a row (the real count was 1, confirmed once a 4th fetch succeeded) even though the POST that created the comment had already returned a valid id and the correct `comment-parent` task relationship. Always inspect the raw response for an `err` field before trusting a `.get(..., default)` count of 0 — a swallowed rate-limit error is a distinct failure mode from real ClickUp eventual-consistency staleness, and retrying immediately (rather than treating 0 as "confirmed no comments" or re-diagnosing from scratch) resolves it in one or two more attempts.

**Second confirmed occurrence, 2026-08-12, task 869eh547j (a REVIEW-status task, not a verify-before-report re-fetch) — this time a genuine near-miss, not just a false log line.** Step 1's very first comment fetch on this task hit the exact same APP_002 response; `d.get('comments', [])` silently read it as `NUM COMMENTS: 0`, and the immediately-following task-status GET *also* hit APP_002 (caught only because that script printed the un-defaulted status/list/name fields as `None`, which looked obviously wrong — a lucky tell, not a designed check). Proceeding on "zero comments" would have meant treating a task that already had an implementer's own two prior progress comments (PR opened, then "ready for review" after a develop-merge) as a fresh, comment-less dispatch — risking a redundant re-implementation or a missed instruction. The review itself was re-run independently before the omission was caught (triggered by cross-checking this exact knowledge doc mid-session), and turned out consistent with what the missed comments said, so no incorrect action resulted — but the near-miss was real, not hypothetical: had one of those comments carried an AUTO-BLOCKED marker or a "hold off, X is broken" note, it would have been silently skipped. Fix applied this session: added an explicit `err`-key check directly into `jengo-agi`'s `AgentCoordinator.cs` prompt templates for both the TODO (Step 0) and REVIEW (Step 1) comment-fetch instructions, so future sessions carry the warning inline rather than depending on having independently read this file. See `jengo-knowledge-private/logs/harness-evolution.log.md` 2026-08-12 entry.

## Cross-reference

- Source: SEO God pSEO Velocity Integration session 2026-05-10. Three scripts produced as artefacts:
  `worktrees/seo-god-869cru8gr-v2/scripts/create_pseo_clickup_tasks.py`,
  `refine_pseo_clickup_tasks.py`,
  `migrate_pseo_to_toplevel.py`.
  All re-runnable templates for future ClickUp automation.
- Identity reference: `jengo-identity-private/ORCHESTRATION_IDENTITY.md` line 45 already noted "no ClickUp MCP, use curl" — this file fills in the *which endpoints, which IDs, which gotchas*.
