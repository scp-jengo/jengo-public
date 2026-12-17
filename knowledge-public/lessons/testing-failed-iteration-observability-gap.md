---
title: Repeated TESTING FAILED loops often signal an observability gap, not a functional bug
type: pattern
tags: [debugging, testing, ui, observability, agents]
---

# Repeated TESTING FAILED loops often signal an observability gap

## The case

A task said: "crawling another site as a source only finds the homepage; it should crawl all pages." Three rounds of PRs shipped:

1. Multi-page crawl through same-domain link extraction. Tester: "I don't see the crawled pages under content."
2. A 4-tier strategy (plugin, CMS API, sitemap, link extraction). Tester: "it's not importing the pages... 12,500 tokens, this does not show if any pages are imported."
3. A PR that only surfaced the crawled page count, strategy and list of URLs in the UI, with no change to crawl logic.

The token count in the second failure was the giveaway: the crawler was already fetching dozens of pages. The UI showed only a homepage snippet and a number, so the tester concluded nothing was imported.

## The pattern

When a task gets TESTING FAILED across several PRs that each claim to fix the same functional bug, ask before writing more business logic:

1. Does the data model carry enough information for the user to verify success?
2. Does the UI surface it?
3. Can the user answer "did it work?" from what is on screen?

If not, the next PR is a visibility PR, not another functional PR.

## Why agents miss it

The task text and the latest failure comment both point at "the crawler". Reading the comment literally is locally rational. Reading it adversarially, looking for numeric evidence in it that the previous fix worked, breaks the loop.

## The check

On a task with 2 or more prior failed-test PRs, look at derived data the earlier PRs already produced (token counts, row counts, durations, status enums). If it proves the fix worked, ship visibility, not logic. An orchestrator can also flag such tasks: numeric proof of success next to a failure claim is a soft signal.
