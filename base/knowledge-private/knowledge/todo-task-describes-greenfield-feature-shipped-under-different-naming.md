---
name: todo-task-describes-greenfield-feature-shipped-under-different-naming
description: A TODO task's literal spec (controller name, route prefix, entity names) can all differ from an already-shipped equivalent feature — exact-path git log checks miss it; a broad case-insensitive concept grep across the whole codebase catches it.
metadata:
  type: knowledge
---

## What happened

Task 869cf620m (SEO God, "Google Search Console Integration with Rank Tracking") described
a complete greenfield build: `SearchConsoleController`, `GET /api/search-console/{id}/...`
routes, `SearchConsoleService`, and new entities `SearchConsoleConnection`/`TrackedKeyword`/
`KeywordSnapshot`. Zero of those exact names existed in the repo. A literal reading of the
existing TODO-task protocol's step 5b (NAMED-FILE-ALREADY-EXISTS CHECK — `git log -- <exact
path>` for each file the task names as new) would have returned nothing for every one of
them, making this look like genuinely untouched work.

It wasn't. `git log --oneline -- <path>` on `GoogleSearchConsoleController.cs` (found via
`grep -ril "searchconsole"`, not by matching the task's literal name) surfaced five merged
PRs (#193, #194, #253, #270, #605) spanning OAuth connect/callback, encrypted token storage,
CSRF-protected state, a Hangfire daily ingestion job (`GscIngestionWorker` → `GscMetric`),
and a full keyword-rank tracker (`MonitoredKeyword`/`KeywordRanking`, with add/remove/check/
history endpoints) — functionally identical to the task's `TrackedKeyword`/`KeywordSnapshot`
ask, just named differently and living under `/api/gsc` instead of `/api/search-console`.

## Why exact-path checks miss this

`git log -- <path>` (and `gh pr list --search <taskId>`) are exact-match tools. They only
prove "this literal string doesn't appear," never "this concept doesn't exist under a
different name." A feature can be functionally complete while every proper noun in its
implementation differs from whatever noun the task author happened to type — because the
task was written from a product spec, not from a reading of the current codebase.

## What actually worked

A case-insensitive, topic-keyword grep across the whole codebase (not the task's literal
class/route names) *before* concluding anything is new:

```
grep -ril "searchconsole" --include="*.cs" .
grep -ril "search-console\|SearchConsole" --include="*.tsx" --include="*.ts" .
```

This surfaced the real controller/service/entities immediately. The follow-up
`git log --oneline -- <file>` then gave the PR history needed to understand what shipped
and when, exactly as 5b describes — the gap was only in *finding the file*, not in what to
do once found.

## Reusable principle

Before implementing any TODO task that names specific new files/classes/routes, do a broad
concept-level grep (product-domain keywords, not the task's literal identifier names) across
the relevant language extensions in the whole repo — frontend and backend — in addition to
the exact-path check in step 5b. If it hits, treat the existing code as the real baseline:
read every file, diff it against the task's own acceptance criteria line by line, and scope
the PR to only the gap. Do not duplicate the concept under the task's literal names (a
parallel `SearchConsoleController`/`TrackedKeyword` here would have created two live GSC
token-storage code paths on the same `Website` row — a real correctness risk, not just
redundant code).

## Follow-through in this case

Extended the existing `GoogleSearchConsoleController` (kept its `/api/gsc` prefix) with the
five endpoints the task actually still needed (keywords/pages/device/country breakdowns +
period comparison), and reused `MonitoredKeyword`/`KeywordRanking` + its existing `/history`
endpoint for the frontend's "keyword position tracker with sparklines" requirement instead of
inventing `TrackedKeyword`/`KeywordSnapshot`. The only genuinely-new deliverable was the
`/search-console` dashboard page itself, which truly did not exist under any name.

## Connections

[[a client-manager-app-page-never-wired-to-i18n-despite-prebuilt-keys]] — a related but
inverse case: infrastructure existed and was correctly named, but was never wired into the
UI that was supposed to consume it. Both patterns share the same root lesson: read the
codebase before trusting a task description's framing of what is or isn't already there.
